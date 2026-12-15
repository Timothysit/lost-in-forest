"""Idea 1 for parallelograms (§17): E(K) = zeta iff every escape path of K that fits the width strip S at some rotation
has length >= zeta (paths that escape S have length >= zeta by Zalgaller). Such a 'class (b)' path, rotated so that it
fits S at the identity, satisfies: 0 <= y <= 1, width across the slanted direction m (normal of S2) >= h2, and escapes K.
Multistart SCP minimisation of length over class (b)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, cvxpy as cp, warnings, time; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from lif.escape import polygon, linearise, margin_ratio, length
from lif.zalgaller import ZETA


def para(th, L):
    k = 1 / np.tan(th); return polygon([(0, 0), (L, 0), (L + k, 1), (k, 1)])


def is_b(P, F, um, h2, tol=1e-7):
    r, _ = margin_ratio(P, F, 20000)
    w = (P @ um).max() - (P @ um).min()
    return r >= 1 - 1e-6 and w >= h2 - tol and P[:, 1].min() >= -tol and P[:, 1].max() <= 1 + tol


def optimise_b(P, F, m_dir, h2, M=2880, iters=300, trust=0.05):
    um = np.array([np.cos(m_dir), np.sin(m_dir)])
    t = np.linspace(0, 2 * np.pi, M, endpoint=False)
    if not is_b(P, F, um, h2): return None
    N = len(P); X = cp.Variable((N, 2)); L0 = length(P); best = (L0, P); rho = trust * L0
    for it in range(iters):
        A, rhs, val = linearise(P, F, t)
        keep = val <= 1.5                              # all relevant rotations, no active-set gamble
        proj = P @ um; i, j = int(proj.argmax()), int(proj.argmin())
        cons = [A[keep] @ cp.vec(X, order="C") >= rhs[keep] + 2e-5, X[:, 1] >= 0, X[:, 1] <= 1,
                (X[i] - X[j]) @ um >= h2, cp.abs(X - P) <= rho]
        try:
            cp.Problem(cp.Minimize(cp.sum(cp.norm(X[1:] - X[:-1], axis=1))), cons).solve(solver=cp.CLARABEL)
        except cp.error.SolverError:
            X.value = None
        Pn = X.value
        if Pn is not None and is_b(Pn, F, um, h2) and length(Pn) < best[0] - 1e-9:
            best = (length(Pn), Pn); P = Pn; rho = min(rho * 1.5, trust * best[0])
        else:
            rho /= 2
            if rho < 1e-7: break
    return best


def subdiv(P, k):
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        for s in np.linspace(0, 1, k + 1)[1:]: out.append(a + s * (b - a))
    return np.array(out)


def starts(th, L, h2, m_dir):
    """Zalgaller's curve in the band (as is / mirrored / reversed) with a tail along the band reaching width h2 along m;
    and straight segments along the band. All scaled/translated so 0 <= y <= 1."""
    from lif.zalgaller import curve
    um = np.array([np.cos(m_dir), np.sin(m_dir)])
    Z = curve(24)
    out = []
    for flipx in (1, -1):
        for rev in (False, True):
            P = Z * np.array([flipx, 1]); P = P[::-1] if rev else P
            P = P - [0, P[:, 1].min()]
            for side in (1, -1):                       # tail along +-x from the last point until width >= h2
                d = np.array([side, 0.0])
                if abs(d @ um) < 1e-9: continue
                tail = P[-1].copy()
                for ext in np.linspace(0, 6, 601):
                    Q = np.vstack([P, P[-1] + ext * d])
                    if (Q @ um).max() - (Q @ um).min() >= h2 + 1e-6: out.append(Q); break
    k = 1 / np.tan(th)
    for y in (0.0, 0.5, 1.0):                          # straight segments along the band, long enough to escape K
        out.append(subdiv(np.array([[0.0, y], [L + abs(k) + 0.2, y]]), 8))
    return out


def job(args):
    th_d, L, i = args
    th = np.radians(th_d); F = para(th, L); h2 = L * np.sin(th); m_dir = np.pi / 2 + th
    P0 = starts(th, L, h2, m_dir)[i]
    r = optimise_b(P0, F, m_dir, h2)
    return th_d, L, h2, i, length(P0), (None if r is None else r[0])


if __name__ == "__main__":
    cases = [(60, 2.0), (40, 2.4), (50, 2.8)]
    jobs = [(c[0], c[1], i) for c in cases for i in range(len(starts(np.radians(c[0]), c[1], c[1] * np.sin(np.radians(c[0])), np.pi / 2 + np.radians(c[0]))))]
    t0 = time.time()
    with Pool(3) as p:
        res = p.map(job, jobs)
    for th_d, L in cases:
        v = sorted(r[5] for r in res if r[0] == th_d and r[1] == L and r[5] is not None)
        n = sum(1 for r in res if r[0] == th_d and r[1] == L)
        h2 = L * np.sin(np.radians(th_d))
        print(f"theta {th_d} L {L} h2 {h2:.3f}: class-(b) local minima (best first): "
              + ", ".join(f"{x:.4f}" for x in v[:6]) + f"   [{len(v)} of {n} starts; zeta {ZETA:.4f}]", flush=True)
    print(f"{time.time() - t0:.0f} s")
