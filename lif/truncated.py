"""Truncated-caliper competitors (proof §12): explicit escape paths shorter than zeta, verified with exact support
functions.

Symmetric family (mirror x -> a - x), w = 1:
    A = (a, 0) -> T1 = u(t1) -> arc about B = 0 (radius 1, normals t1..t2) -> T2 = u(t2) -> C1 = (cx, cy)
      -> C2 = (a - cx, cy) -> T2' -> arc about A (normals pi - t2 .. pi - t1) -> T1' -> B.
Zalgaller's curve is a = sec phi, t1 = phi, t2 = 90 deg - 2 psi, cx = a/2, cy = 1 (so C1 = C2 = C).
Escape from a convex polygon K at rotation r: max over circuits c of F_c(r) >= 0 (freeness.circuits).
"""
import numpy as np
from scipy.optimize import minimize
from lif.freeness import circuits
from lif.zalgaller import phi, psi, ZETA

D = np.degrees
BOUNDS = [(0.9, 1.3), (0.05, 0.7), (0.3, 0.9), (0.3, 0.75), (0.8, 1.05)]
Z0 = np.array([1 / np.cos(phi), phi, np.pi / 2 - 2 * psi, 0.5 / np.cos(phi), 1.0])


def u(s):
    s = np.atleast_1d(s); return np.c_[np.cos(s), np.sin(s)]


def pieces(x):
    a, t1, t2, cx, cy = x
    A = np.array([a, 0.0]); B = np.zeros(2)
    T1, T2 = u(t1)[0], u(t2)[0]
    T1m, T2m = np.array([a - T1[0], T1[1]]), np.array([a - T2[0], T2[1]])
    C1, C2 = np.array([cx, cy]), np.array([a - cx, cy])
    pts = np.array([A, T1, T2, C1, C2, T2m, T1m, B])
    arcs = [(B, t1, t2), (A, np.pi - t2, np.pi - t1)]
    L = (np.linalg.norm(A - T1) + (t2 - t1) + np.linalg.norm(T2 - C1) + np.linalg.norm(C1 - C2)
         + np.linalg.norm(C2 - T2m) + (t2 - t1) + np.linalg.norm(T1m - B))
    return pts, arcs, L


def support(x, s):
    pts, arcs, _ = pieces(x)
    s = np.atleast_1d(s)
    v = (u(s) @ pts.T).max(1)
    for c, lo, hi in arcs:
        inside = np.mod(s - lo, 2 * np.pi) <= (hi - lo)
        v = np.where(inside, np.maximum(v, u(s) @ c + 1), v)
    return v


def escape_margin(x, V, r, sigma=1.0):
    """Max over circuits of F_c(r) for the curve scaled by sigma about B (array over rotations r)."""
    best = np.full(len(r), -np.inf)
    for ang, lam, rhs in circuits(V):
        best = np.maximum(best, sigma * sum(l * support(x, ai - r) for ai, l in zip(ang, lam)) - rhs)
    return best


def optimise(V, x0=Z0, n=1440, rounds=4, delta=0.0):
    """Minimise length subject to escape margin >= delta on a rotation grid, refined around the active set."""
    r = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x = np.array(x0, float)
    for _ in range(rounds):
        cons = [{"type": "ineq", "fun": lambda y, r=r: escape_margin(y, V, r) - delta},
                {"type": "ineq", "fun": lambda y: y[2] - y[1]}]
        res = minimize(lambda y: pieces(y)[2], x, constraints=cons, method="SLSQP", bounds=BOUNDS,
                       options=dict(maxiter=500, ftol=1e-14))
        x = res.x
        fine = np.linspace(0, 2 * np.pi, 100000, endpoint=False)
        m = escape_margin(x, V, fine)
        bad = fine[m < delta + 1e-9]
        r = np.unique(np.r_[r, bad[:: max(1, len(bad) // 3000)]])
    return x


def certify(x, V, M=4_000_000, sigma=None):
    """Grid + Lipschitz check that the curve x, scaled by sigma >= 1, escapes K at every rotation.
    |dF_c/dr| <= (sum lam) * sigma * R, R the largest distance of a curve point from B (a support function of a set in
    the disc of radius R is R-Lipschitz in the angle). Without sigma, the smallest sigma on a doubling ladder that
    passes is used. Returns (ok, certified length, sigma, min margin, error bound)."""
    pts, arcs, L = pieces(x)
    R = max(np.linalg.norm(pts, axis=1).max(), max(np.linalg.norm(c) + 1 for c, _, _ in arcs))
    lam_max = max(lam.sum() for _, lam, _ in circuits(V))
    r = np.linspace(0, 2 * np.pi, M, endpoint=False)
    ladder = [sigma] if sigma is not None else [1 + k * 1e-6 for k in (1, 2, 4, 8, 16, 32, 64, 128, 256)]
    for sg in ladder:
        m = min(escape_margin(x, V, rc, sg).min() for rc in np.array_split(r, 80))
        err = lam_max * sg * R * np.pi / M
        if m > err:
            return True, sg * L, sg, m, err
    return False, sg * L, sg, m, err


def triangle_V(g):
    """Isosceles triangle of height 1, base angles g (radians)."""
    k = 1 / np.tan(g)
    return [(0, 0), (2 * k, 0), (k, 1)]


def trapezoid_V(b, l):
    """Symmetric trapezoid of height 1: base [0, b], top of length l centred."""
    return [(0, 0), (b, 0), ((b + l) / 2, 1), ((b - l) / 2, 1)]


def from_ae(a, e, g, H=1.0):
    """Two-parameter isosceles truncated caliper for base angle g: A = (a, 0); C1 = (a/2 + e, cy) with cy fixed by
    the atom constraint cy + e tan g = H (H = height of the circuit triangle used at the atom); T1, T2 the tangency points from A and C1 to the unit circle about B."""
    cy = H - e * np.tan(g); cx = a / 2 + e
    t1 = np.arccos(1 / a)
    rho, ang = np.hypot(cx, cy), np.arctan2(cy, cx)
    t2 = ang - np.arccos(1 / rho)          # tangent point on the lower-right side of C1 as seen from B
    return np.array([a, t1, t2, cx, cy])


def best_ae(V, g, H=1.0, a0=None, e0=0.02, n=40000):
    """Minimise length over (a, e) subject to escape on an n-point rotation grid (Nelder-Mead on a penalty)."""
    from scipy.optimize import minimize as _min
    r = np.linspace(0, 2 * np.pi, n, endpoint=False)
    a0 = 1 / np.cos(phi) if a0 is None else a0
    def obj(y):
        x = from_ae(y[0], y[1], g, H)
        if not np.all(np.isfinite(x)) or y[1] < 0:
            return 10.0
        m = escape_margin(x, V, r).min()
        return pieces(x)[2] + 1e3 * max(0.0, 1e-9 - m)
    best = None
    for e_start in (e0, 2 * e0, 0.5 * e0):
        res = _min(obj, [a0, e_start], method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-12, maxiter=4000))
        if best is None or res.fun < best.fun:
            best = res
    return from_ae(best.x[0], best.x[1], g, H), best.x


if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    print("isosceles triangles T(g, g), height 1; corner boundary g = psi =", np.degrees(psi))
    for gdeg in [28.0, 28.5, 29.0, 30.0, 31.0, 33.0]:
        g = np.radians(gdeg); V = triangle_V(g)
        x, ae = best_ae(V, g)
        ok, L, sg, m, err = certify(x, V)
        print(f"T({gdeg}): a={ae[0]:.6f} e={ae[1]:.6f} sigma={sg:.7f}  certified length {L:.8f}  "
              f"1 - L/zeta = {1 - L/ZETA:.3e}  certified {ok} (margin {m:.1e} > {err:.1e})", flush=True)
