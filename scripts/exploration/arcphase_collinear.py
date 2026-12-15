"""Step 1 (§16): the optimised vertex V lies on the straight segment from A to u(tau): moving it along that segment changes
neither the length nor the escape minimum."""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from arcphase_family import *
D = np.radians
z = zalgaller_x(); A = np.array([z[0], 0.0])
al, be = D(10.0), 2 * phi + D(2.0); tau = be - phi
V0 = np.array([0.95647518, 0.28994385]); T = u(tau)   # V0: optimised V with tau = beta - phi fixed (step-1 run)
W = (A + T) / 2                                   # point on the straight segment A - T(tau)
for lam in [0, 0.001, 0.01, 0.05, 0.2, 0.5, 1.0]:
    V = (1 - lam) * V0 + lam * W
    x = z.copy(); x[1], x[2], x[3] = V[0], V[1], tau
    c = build(x); m = Fmin(c, al, be)
    print(f"lam {lam:5.3f}: length {c.length:.10f}  Fmin {m:.10f}  escape length - zeta {c.length/m - ZETA:+.4e}")
