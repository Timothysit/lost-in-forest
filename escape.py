"""Numerical shortest escape paths for convex polygonal forests (and strips).

A path P escapes the forest K = {x : n_j . x <= b_j} iff for every rotation t of the path
there is a balanced circuit nu (lambda >= 0, sum lambda_j n_j = 0) with
        sum_j lambda_j h_P(phi_j - t) >= sum_j lambda_j b_j,
where h_P is the support function of P and phi_j the angle of n_j (Farkas; see
literature_notes.md). For a triangle there is exactly one circuit.

Optimisation: sequential convex programming. With the supporting vertex of every
(orientation, normal) pair frozen at its current argmax, the constraint is linear in the
vertex coordinates and is a *restriction* of the true one (h >= any vertex projection), so
every iterate is a genuine escape path on the sampled orientations. Minimise polyline
length (an SOCP), re-pick argmaxes, repeat.
"""
import numpy as np
import cvxpy as cp
from itertools import combinations

ZETA = 2.27829164144  # Zalgaller's strip constant (width 1)


# ---------------------------------------------------------------- forests
class Forest:
    def __init__(self, normals, offsets, name=""):
        n = np.asarray(normals, float)
        self.n = n / np.linalg.norm(n, axis=1, keepdims=True)
        self.b = np.asarray(offsets, float) / np.linalg.norm(n, axis=1)
        self.phi = np.arctan2(self.n[:, 1], self.n[:, 0])
        self.name = name
        self.circuits = self._circuits()          # list of (idx array, lambda array, B)

    def _circuits(self):
        out, m = [], len(self.n)
        for i, j in combinations(range(m), 2):    # antipodal pairs
            if np.allclose(self.n[i], -self.n[j], atol=1e-12):
                lam = np.array([.5, .5]); idx = np.array([i, j])
                out.append((idx, lam, lam @ self.b[idx]))
        for i, j, k in combinations(range(m), 3):
            cr = lambda a, c: a[0] * c[1] - a[1] * c[0]
            lam = np.array([cr(self.n[j], self.n[k]), cr(self.n[k], self.n[i]), cr(self.n[i], self.n[j])])
            if np.all(lam > 1e-12) or np.all(lam < -1e-12):
                lam = np.abs(lam) / np.abs(lam).sum(); idx = np.array([i, j, k])
                out.append((idx, lam, lam @ self.b[idx]))
        return [c for c in out if c[2] > 0]


def polygon(V, name=""):
    """Convex polygon from CCW vertices."""
    V = np.asarray(V, float)
    E = np.roll(V, -1, 0) - V
    N = np.stack([E[:, 1], -E[:, 0]], 1)          # outward for CCW
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    return Forest(N, (N * V).sum(1), name)


def strip(w=1.0):
    return Forest([[0, 1], [0, -1]], [w / 2, w / 2], f"strip w={w}")


def triangle(a_deg, b_deg, base=1.0):
    """Triangle with base [0,base] on the x-axis and base angles a (left), b (right)."""
    a, b = np.radians(a_deg), np.radians(b_deg)
    # apex from law of sines
    L = base * np.sin(b) / np.sin(a + b)
    V = [[0, 0], [base, 0], [L * np.cos(a), L * np.sin(a)]]
    return polygon(V, f"triangle {a_deg}-{b_deg}")


def min_width(F):
    """Minimal width of a bounded polygonal forest (min over edges of max distance)."""
    V = vertices(F)
    return min((F.b[k] - V @ F.n[k]).max() for k in range(len(F.n)))


def vertices(F):
    """Vertices of a bounded polygon forest (intersect consecutive sides by angle)."""
    order = np.argsort(F.phi)
    n, b = F.n[order], F.b[order]
    V = [np.linalg.solve(np.array([n[i], n[(i + 1) % len(n)]]), [b[i], b[(i + 1) % len(n)]])
         for i in range(len(n))]
    return np.array(V)


# ---------------------------------------------------------------- evaluation
def unit(a):
    return np.stack([np.cos(a), np.sin(a)], -1)


def margin_ratio(P, F, M=20000):
    """min over orientations t of max over circuits of A_nu(t)/B_nu  (>=1 <=> escapes).
    The path can be scaled by 1/ratio to sit exactly on the escape threshold."""
    t = np.linspace(0, 2 * np.pi, M, endpoint=False)
    best = np.full(M, -np.inf)
    for idx, lam, B in F.circuits:
        A = sum(l * (unit(F.phi[j] - t) @ P.T).max(1) for j, l in zip(idx, lam))
        best = np.maximum(best, A / B)
    return best.min(), t[best.argmin()]


def length(P):
    return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def escape_length(P, F, M=200000):
    """Length of P rescaled to the exact escape threshold (dense-grid check)."""
    r, _ = margin_ratio(P, F, M)
    return length(P) / r


# ---------------------------------------------------------------- optimisation
def linearise(P, F, t, tau=0.0):
    """Rows A (M, 2N) and rhs so that A @ vec(X) >= rhs restricts the escape constraint.
    tau > 0 replaces each support max by tau*logsumexp (>= max), whose linearisation spreads
    weight over near-maximal vertices; tau = 0 is the plain argmax subgradient."""
    N, M = len(P), len(t)
    best_val = np.full(M, -np.inf)
    A = np.zeros((M, N, 2)); rhs = np.zeros(M)
    for idx, lam, B in F.circuits:
        U = unit(F.phi[idx][None, :] - t[:, None])          # (M, k, 2)
        proj = U @ P.T                                      # (M, k, N)
        val = (lam * proj.max(2)).sum(1) / B
        if tau > 0:
            z = proj / tau
            zmax = z.max(2, keepdims=True)
            w = np.exp(z - zmax); w /= w.sum(2, keepdims=True)
            g = tau * (np.log(np.exp(z - zmax).sum(2)) + zmax[..., 0])   # (M, k)
            const = g - (w * proj).sum(2)                   # >= 0
        else:
            w = (proj == proj.max(2, keepdims=True)).astype(float)
            w /= w.sum(2, keepdims=True)
            const = np.zeros(proj.shape[:2])
        rows = np.einsum("k,mki,mkd->mid", lam, w, U)        # (M, N, 2)
        r = B - (lam * const).sum(1)
        sel = val > best_val
        best_val[sel] = val[sel]; A[sel] = rows[sel]; rhs[sel] = r[sel]
    return A.reshape(M, 2 * N), rhs, best_val


def optimise(P0, F, M=720, iters=60, tol=1e-9, verbose=False, tau_rel=0.0, active=0.03,
             trust=0.1):
    """Sequential convex programming with an active set and a box trust region."""
    P = np.array(P0, float)
    P = P - P[0]
    r, _ = margin_ratio(P, F, M)
    P = P / r                                      # start exactly feasible
    N = len(P)
    t = np.linspace(0, 2 * np.pi, M, endpoint=False)
    X = cp.Variable((N, 2))
    hist = [length(P)]
    rho = trust * length(P)
    for it in range(iters):
        A, rhs, val = linearise(P, F, t, tau_rel * length(P))
        keep = val <= val.min() * (1 + active)       # active set: near-tight orientations
        cons = [X[0] == 0, A[keep] @ cp.vec(X, order="C") >= rhs[keep],
                cp.abs(X - P) <= rho]
        obj = cp.Minimize(cp.sum(cp.norm(X[1:] - X[:-1], axis=1)))
        try:
            cp.Problem(obj, cons).solve(solver=cp.CLARABEL)
            Pn = X.value
        except cp.error.SolverError:
            Pn = None
        if Pn is None:
            rho /= 2
            continue
        r, _ = margin_ratio(Pn, F, M)                # dropped rows may now bind
        if r < 1:
            Pn = Pn / r
        Ln = length(Pn)
        if Ln >= hist[-1] - tol:                     # no progress: shrink or stop
            rho /= 2
            if rho < 1e-7 * hist[-1]:
                break
            continue
        if verbose:
            print(f"  it {it:3d}  len {Ln:.8f}  rho {rho:.2e}  active {keep.sum()}")
        hist.append(Ln)
        P = Pn
        rho = min(rho * 1.5, trust * Ln)
    return P, hist


def anneal(P, F, M=1440, taus=(3e-2, 1e-2, 3e-3, 1e-3, 3e-4, 0.0), iters=40, verbose=False):
    for tr in taus:
        P, h = optimise(P, F, M=M, iters=iters, tau_rel=tr)
        if verbose:
            print(f"  tau {tr:.0e}: len {escape_length(P, F):.8f}")
    return P


def multistart(F, n_vertices=(4, 8, 16), starts=8, seed=0, M=720, iters=60, extra_inits=()):
    rng = np.random.default_rng(seed)
    results = []
    inits = list(extra_inits)
    for nv in n_vertices:
        for _ in range(starts):
            inits.append(rng.normal(size=(nv, 2)))
    for P0 in inits:
        try:
            P, h = optimise(P0, F, M=M, iters=iters)
        except Exception as e:  # solver hiccup
            continue
        results.append((escape_length(P, F), P))
    results.sort(key=lambda x: x[0])
    return results


def subdivide(P, k=2):
    """Insert k-1 equally spaced points into every segment."""
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        for j in range(1, k + 1):
            out.append(a + (b - a) * j / k)
    return np.array(out)


def refine(P, F, rounds=3, M0=720, iters=80, verbose=False):
    """Continuation: subdivide segments and re-optimise with finer orientation sampling."""
    M = M0
    for r in range(rounds):
        P = subdivide(P, 2)
        M = int(M * 1.5)
        P = anneal(P, F, M=M, iters=iters, taus=(1e-3, 3e-4, 1e-4, 0.0))
        if verbose:
            print(f"  refine {r}: verts {len(P)}  M {M}  len {escape_length(P, F):.8f}")
    return P


def solve(F, n_vertices=(4, 6, 8, 12), starts=6, seed=0, keep=3, rounds=3, verbose=False):
    """Multistart on coarse paths, then refine the `keep` best."""
    res = multistart(F, n_vertices=n_vertices, starts=starts, seed=seed)
    out = []
    for L, P in res[:keep]:
        Pr = refine(P, F, rounds=rounds, verbose=verbose)
        out.append((escape_length(Pr, F), Pr))
    out.sort(key=lambda x: x[0])
    return out
