"""Past the arc boundary of Theorem A (beta > 2 phi): exact evaluation of a curve family for the optimum.

Frame of §0: B = 0, A = (a, 0), Zalgaller: a = sec phi, C = (tan psi, 1).
Family:  A -> V -> tangent to the unit circle about B at normal tau -> arc about B, normals [tau, 90 - 2 psi]
         -> tangent to C -> C -> tangent to the unit circle about A0 = (a0, 0) at normal 90 + 2 psi -> arc about A0,
         normals [90 + 2 psi, 180 - phi] -> tangent -> B.
(The A-side half is kept as in Zalgaller's curve, with its own centre a0; only the B-arc's start is modified.)
Escape of T(alpha, beta) of height 1: F(t) = h(t) + p h(t + pi + alpha) + q h(t + pi - beta) >= 1 for all t,
p = sin beta / sin(alpha + beta), q = sin alpha / sin(alpha + beta).  F is evaluated exactly from the support function
(points and arcs in closed form); its minimum is found on a fine grid and refined by bounded 1-D minimisation.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
from scipy.optimize import minimize_scalar, minimize
from lif.zalgaller import phi, psi, ZETA

TAU = 2 * np.pi


def u(t): return np.array([np.cos(t), np.sin(t)])


class Curve:
    """Convex chain given by points and arcs (centre, radius, normal range); support function in closed form."""
    def __init__(self, pts, arcs, length):
        self.P = np.array(pts); self.arcs = arcs; self.length = length
    def h(self, t):
        t = np.atleast_1d(t).astype(float)
        U = np.c_[np.cos(t), np.sin(t)]
        v = (U @ self.P.T).max(1)
        for c, r, lo, hi in self.arcs:
            tt = np.mod(t - lo, TAU)
            inside = tt <= (hi - lo)
            v = np.where(inside, np.maximum(v, U @ c + r), v)
        return v


def build(x):
    """x = (a, vx, vy, tau, cx, cy, a0) -> Curve, or None if not a valid convex chain."""
    a, vx, vy, tau, cx, cy, a0 = x
    A, V, C, A0 = np.array([a, 0.0]), np.array([vx, vy]), np.array([cx, cy]), np.array([a0, 0.0])
    t_hi = np.pi / 2 - 2 * psi
    if not (phi - 0.2 < tau < t_hi - 1e-3): return None
    T1 = u(tau); T2 = u(t_hi)
    # tangent from T2 (direction perpendicular to normal t_hi) must reach C: C . u(t_hi) = 1 (C on the tangent line)
    # we do not enforce; instead the path T2 -> C is a straight segment (valid if C is outside the circle in a convex way)
    s1, s2 = np.pi / 2 + 2 * psi, np.pi - phi
    T3 = A0 + u(s1); T4 = A0 + u(s2)
    pts = [A, V, T1, T2, C, T3, T4, np.zeros(2)]
    L = (np.linalg.norm(V - A) + np.linalg.norm(T1 - V) + (t_hi - tau) + np.linalg.norm(C - T2)
         + np.linalg.norm(T3 - C) + (s2 - s1) + np.linalg.norm(T4))
    arcs = [(np.zeros(2), 1.0, tau, t_hi), (A0, 1.0, s1, s2)]
    return Curve(pts, arcs, L)


def zalgaller_x():
    a = 1 / np.cos(phi)
    T1 = u(phi)
    return np.array([a, (a + T1[0]) / 2, T1[1] / 2, phi, np.tan(psi), 1.0, a])   # V = midpoint of A-T1


def Fmin(curve, al, be, M=200000, refine=12):
    s = al + be; p, q = np.sin(be) / np.sin(s), np.sin(al) / np.sin(s)
    F = lambda t: curve.h(t) + p * curve.h(t + np.pi + al) + q * curve.h(t + np.pi - be)
    t = np.linspace(0, TAU, M, endpoint=False); f = F(t)
    best = f.min()
    for k in np.argsort(f)[:refine]:
        r = minimize_scalar(lambda x: F(np.array([x]))[0], bounds=(t[k] - TAU / M, t[k] + TAU / M),
                            method="bounded", options=dict(xatol=1e-13))
        best = min(best, r.fun)
    return best


def escape_length(x, al, be, **kw):
    c = build(x)
    if c is None: return 10.0
    m = Fmin(c, al, be, **kw)
    return c.length / m if m > 0 else 10.0


if __name__ == "__main__":
    D = np.radians
    al, be = D(10.0), 2 * phi + D(2.0)
    x0 = zalgaller_x()
    c0 = build(x0)
    print(f"T(10, 2phi+2 = {np.degrees(be):.3f}): Zalgaller length {c0.length:.10f} (zeta {ZETA:.10f}), "
          f"Fmin {Fmin(c0, al, be):.10f}, escape length {escape_length(x0, al, be):.10f}")
    # chord cut of Proposition S: V = T1 (vertex), tau = phi + eps
    for ed in (0.5, 1.0, 2.0):
        x = x0.copy(); x[1:3] = u(phi); x[3] = phi + D(ed)
        print(f"  chord cut eps = {ed}: escape length - zeta = {escape_length(x, al, be) - ZETA:+.3e} "
              f"(predicted saving {-(D(ed) - 2 * np.sin(D(ed) / 2)):+.3e})")
