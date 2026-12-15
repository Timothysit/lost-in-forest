"""Parallelograms of minimum width 1 (step 1 of the quadrilateral extension).
K = S ∩ S2: S the width strip (normal 90 deg), S2 the strip between the slanted sides (normal 90 + theta), width
h2 = L sin(theta) >= 1, L = base length, theta = slant angle. Escape <=> at every rotation, width across S >= 1 or
width across S2 >= h2. Disjunctive calibration with Zalgaller's measure: each source t uses either the strip pair
(u_t, u_{t+pi}) (mass m) or the S2 pair (u_{t+g}, u_{t+g+pi}) (mass m / h2), g = theta.
Prints, per (theta, L): already covered (Cor. G triangle / Cor. G' rectangle), else the worst convex-path ledger
max|R| over all switching sets (<= 1 needed), with the gap atom on the strip (best split) or switched."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np
from lif.calibration import source
from lif.zalgaller import phi, psi, ZETA
D = np.degrees
NE = 720; ANG = np.linspace(0, 2 * np.pi, NE, endpoint=False); E = np.c_[np.cos(ANG), np.sin(ANG)]
POS = np.linspace(0, 2 * np.pi, 1200)[1:-1]
C2PHI, C2PSI = 1 / np.tan(2 * phi), 1 / np.tan(2 * psi)


def contrib(dirs, ms, split=None):
    rel = np.mod(dirs + np.pi / 2, 2 * np.pi)
    U = np.c_[np.cos(dirs), np.sin(dirs)] * ms[:, None]
    on_gap = np.isclose(rel, 0) | np.isclose(rel, 2 * np.pi)
    keep = (rel[None, :] > POS[:, None]) & ~on_gap[None, :]
    V = keep.astype(float) @ U
    if split is not None:
        V += (1 - split) * U[on_gap].sum(0)[None, :]
    return V @ E.T


def covered(theta, L):
    """Cor. G: a triangle with base [0, L] (bottom side) and apex on the top side [k, L + k], k = cot theta, in
    Theorem A's region: cot alpha = x, cot beta = L - x >= cot 2phi and (x (L-x) - 1) >= cot 2psi (L) .
    Cor. G': a 1 x 2.047 rectangle fits: L - k >= sqrt(zeta^2 - 1)."""
    k = 1 / np.tan(theta)
    if L - k >= np.sqrt(ZETA ** 2 - 1): return "G'"
    for x in np.linspace(max(k, 0), min(L, L + k), 400):
        if x >= C2PHI and L - x >= C2PHI and x * (L - x) - 1 >= C2PSI * L: return "G"
    return None


def worst(theta, h2, n_arc=150):
    g = theta
    t, m = source(n_arc=n_arc)
    arc = 0
    for ts, ms in zip(t[:-1], m[:-1]):
        S = contrib(np.array([ts, ts + np.pi]), np.array([ms, ms]))
        S2 = contrib(np.array([ts + g, ts + g + np.pi]), np.array([ms, ms]) / h2)
        arc = arc + np.maximum(S, S2)
    ta, mu = t[-1], m[-1]
    on_strip = min((arc + contrib(np.array([ta, ta + np.pi]), np.array([mu, mu]), f)).max() for f in np.linspace(0, 1, 21))
    switched = min((arc + contrib(np.array([ta + g, ta + g + np.pi]), np.array([mu, mu]) / h2, f)).max()
                   for f in np.linspace(0, 1, 21))
    return on_strip, switched


if __name__ == "__main__":
    for th_d in (40, 50, 60, 70, 80):
        th = np.radians(th_d)
        for L in (1.2, 1.6, 2.0, 2.4, 2.8, 3.2, 3.6):
            h2 = L * np.sin(th)
            if h2 < 1: continue
            cov = covered(th, L)
            if cov:
                print(f"theta {th_d:2d} L {L:.1f} h2 {h2:.3f}: covered by Cor. {cov}", flush=True); continue
            a, b = worst(th, h2)
            print(f"theta {th_d:2d} L {L:.1f} h2 {h2:.3f}: worst ledger  atom on strip {a:.4f}  atom switched {b:.4f}"
                  f"  -> {'OK' if min(a, b) <= 1 + 1e-6 else 'fails'}", flush=True)
