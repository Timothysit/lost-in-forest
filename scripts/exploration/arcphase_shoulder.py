"""Shoulder ansatz past Theorem A's arc boundary (§16 step 3): curve forced by an exactly tight calibration with a
shoulder arc of radius 1 - q, centre q a u(beta), in the overlap window; A-arc end phi_A and shoulder start s1 solved
from tangency + the ledger's x-component. Built exactly and its escape length measured (arcphase_family.Curve/Fmin)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import fsolve, brentq
from arcphase_family import Curve, Fmin, u, phi, psi, ZETA

D = np.radians; Dg = np.degrees


def omega_of(a):
    return brentq(lambda w: 2 - a * np.cos(w) - 2 * np.sin(w), 0.1, np.pi / 2 - 1e-9)


def shoulder_curve(al, be):
    q = np.sin(al) / np.sin(al + be); r = 1 - q
    def eqs(v):
        phA, s1 = v
        a = 1 / np.cos(phA); c = q * a * u(be); w = omega_of(a)
        e1 = a * np.cos(s1) - (c @ u(s1) + r)
        lo, mid, hi = np.pi - w, np.pi + s1 - be, np.pi - phA
        x = (np.sin(mid) - np.sin(lo)) + (1 - q) * (np.sin(hi) - np.sin(mid))
        return [e1, x + np.sin(s1)]
    phA, s1 = fsolve(eqs, [phi, phi + D(0.3)], xtol=1e-14)
    a = 1 / np.cos(phA); c = q * a * u(be); w = omega_of(a); n = be - phA
    A = np.array([a, 0.0]); P0 = c + r * u(s1); Ps = c + r * u(n); Pb = u(n); T2 = u(w)
    # corner: C.u(w) = 1, (C - A).u(pi - w) = 1
    M = np.array([u(w), u(np.pi - w)]); C = np.linalg.solve(M, [1.0, 1 + A @ u(np.pi - w)])
    T3 = A + u(np.pi - w); T4 = A + u(np.pi - phA)
    pts = [A, P0, Ps, Pb, T2, C, T3, T4, np.zeros(2)]
    arcs = [(c, r, s1, n), (np.zeros(2), 1.0, n, w), (A, 1.0, np.pi - w, np.pi - phA)]
    L = (np.linalg.norm(P0 - A) + r * (n - s1) + np.linalg.norm(Pb - Ps) + (w - n) + np.linalg.norm(C - T2)
         + np.linalg.norm(T3 - C) + (w - phA) + np.linalg.norm(T4))
    return Curve(pts, arcs, L), dict(q=q, phA=phA, s1=s1, n=n, w=w, C=C)


if __name__ == "__main__":
    for al_d, d_d in [(10, 2), (10, 1), (5, 2), (15, 2)]:
        al, be = D(al_d), 2 * phi + D(d_d)
        c, info = shoulder_curve(al, be)
        m = Fmin(c, al, be)
        print(f"alpha {al_d} beta = 2phi+{d_d}: shoulder curve length {c.length:.9f} (zeta {ZETA:.9f}), Fmin {m:.9f}, "
              f"escape length - zeta {c.length / m - ZETA:+.3e};  C = ({info['C'][0]:.5f}, {info['C'][1]:.7f})", flush=True)
