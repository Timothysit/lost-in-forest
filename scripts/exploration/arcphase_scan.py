"""Step 1 past the arc boundary (proof notes §16): optimise the vertex V and the arc start tau of the family in
arcphase_family.py (A, the corner and the A-side arc fixed at Zalgaller's values) for several (alpha, beta)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, time
from scipy.optimize import minimize
from arcphase_family import *
D = np.radians
z = zalgaller_x(); a = z[0]
def run(al, be):
    def f(y):
        x = z.copy(); x[1], x[2], x[3] = y
        return escape_length(x, al, be, M=40000, refine=8)
    d = be - 2 * phi
    y0 = np.r_[u(phi), phi + d]
    best = None
    for k in range(3):
        r = minimize(f, y0 if best is None else best.x, method="Nelder-Mead",
                     options=dict(xatol=1e-12, fatol=1e-14, maxiter=4000, maxfev=4000, adaptive=True))
        if best is None or r.fun < best.fun: best = r
    y = best.x; x = z.copy(); x[1], x[2], x[3] = y
    gain = escape_length(x, al, be) - ZETA
    V = y[:2]; tau = y[2]
    nAV = np.degrees(np.arctan2(-(V - [a, 0])[0], (V - [a, 0])[1])) % 360   # outward normal of A->V (rotate dir by -90)
    dir_AV = V - np.array([a, 0]); nrm = np.array([dir_AV[1], -dir_AV[0]]); nrm /= np.linalg.norm(nrm)
    print(f"alpha {np.degrees(al):5.1f} beta-2phi {np.degrees(d):4.1f}: gain {gain:+.4e}  (d^3/6 = {d**3/6:.3e}, chord max {-(d-2*np.sin(d/2)):+.3e})"
          f"  tau-phi {np.degrees(tau-phi):.4f}  |V| {np.hypot(*V):.6f}  normal(A->V) {np.degrees(np.arctan2(nrm[1], nrm[0])):.4f} (phi {np.degrees(phi):.4f})", flush=True)
for al_d, dd in [(10, 0.5), (10, 1.0), (10, 2.0), (10, 3.0), (5, 2.0), (15, 2.0)]:
    run(D(al_d), 2 * phi + D(dd))
