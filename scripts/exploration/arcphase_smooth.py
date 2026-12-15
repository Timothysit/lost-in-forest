"""Step 2 (§16): replace the kink by an arc of radius rho tangent to the unit circle about B at normal tau
(centre (1 - rho) u(tau)), joined to A by a tangent at normal phi1 (A.u(phi1) = c.u(phi1) + rho).
rho -> 0 is the kinked caliper; the calibration heuristic predicts rho = 1 - q, q = sin alpha / sin(alpha + beta)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import minimize, brentq
from arcphase_family import Curve, Fmin, u, phi, psi, ZETA

D = np.radians; Dg = np.degrees


def build(tau, rho, a=1 / np.cos(phi)):
    A = np.array([a, 0.0]); c = (1 - rho) * u(tau)
    g = lambda t: A @ u(t) - (c @ u(t) + rho)                  # tangent condition at normal t
    try:
        phi1 = brentq(g, -0.5, tau - 1e-12)
    except ValueError:
        return None
    t_hi = np.pi / 2 - 2 * psi
    T0 = c + rho * u(phi1); T2 = u(t_hi); C = np.array([np.tan(psi), 1.0])
    s1, s2 = np.pi / 2 + 2 * psi, np.pi - phi; A0 = np.array([1 / np.cos(phi), 0.0])
    T3 = A0 + u(s1); T4 = A0 + u(s2)
    pts = [A, T0, u(tau), T2, C, T3, T4, np.zeros(2)]
    arcs = [(c, rho, phi1, tau), (np.zeros(2), 1.0, tau, t_hi), (A0, 1.0, s1, s2)]
    L = (np.linalg.norm(T0 - A) + rho * (tau - phi1) + (t_hi - tau) + np.linalg.norm(C - T2)
         + np.linalg.norm(T3 - C) + (s2 - s1) + np.linalg.norm(T4))
    return Curve(pts, arcs, L), phi1


def esc(tau, rho, al, be, **kw):
    r = build(tau, rho)
    if r is None: return 10.0
    c, _ = r; m = Fmin(c, al, be, **kw)
    return c.length / m


if __name__ == "__main__":
    for al_d, d_d in [(10.0, 2.0), (10.0, 3.0), (5.0, 2.0), (15.0, 2.0)]:
        al, be = D(al_d), 2 * phi + D(d_d)
        q = np.sin(al) / np.sin(al + be)
        f = lambda v: esc(v[0], v[1], al, be, M=40000, refine=8) if 0 <= v[1] < 1 else 10.0
        best = None
        for start in ([be - phi, 0.0], [be - phi + D(1), 1 - q], [be - phi + D(2), 0.5]):
            r = minimize(f, start, method="Nelder-Mead", options=dict(xatol=1e-12, fatol=1e-15, maxiter=3000, adaptive=True))
            if best is None or r.fun < best.fun: best = r
        tau, rho = best.x
        g = esc(tau, rho, al, be) - ZETA
        _, phi1 = build(tau, rho)
        gk = esc(be - phi, 1e-9, al, be) - ZETA
        print(f"T({al_d}, 2phi+{d_d}): best gain {g:+.6e} at rho {rho:.5f} (1 - q = {1 - q:.5f}), tau - phi {Dg(tau - phi):.5f}, "
              f"phi1 - phi {Dg(phi1 - phi):+.5f};  kinked (rho=0, tau = beta - phi) {gk:+.6e}", flush=True)
