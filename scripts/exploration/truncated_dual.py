"""Step 2: dual multipliers of the escape constraints at a converged polyline of the truncated caliper (the
discretised calibration measure). Multiply by the circuit weight of the base (lambda_base) to compare with nu."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp, warnings; warnings.filterwarnings("ignore")
from lif.truncated import best_ae, pieces, triangle_V
from lif.escape import polygon, linearise, margin_ratio, length, optimise
from truncated_optimum import polyline
D = np.degrees
gdeg = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0
g = np.radians(gdeg); V = triangle_V(g); F = polygon(V)
x2, ae = best_ae(V, g)
Lx = pieces(x2)[2]
P = polyline(x2, n_arc=60)
M = 7200
P, hist = optimise(P, F, M=M, iters=400, active=0.02, trust=0.02)
print(f"g={gdeg}: exact truncated caliper {Lx:.6f}; converged polyline ({len(P)} pts) {length(P):.6f} after {len(hist)} steps")
t = np.linspace(0, 2 * np.pi, M, endpoint=False)
A, rhs, val = linearise(P, F, t)
keep = val <= 1 + 1e-3
X = cp.Variable((len(P), 2))
con = A[keep] @ cp.vec(X, order="C") >= rhs[keep]
tr = cp.abs(X - P) <= 1e-2
pr = cp.Problem(cp.Minimize(cp.sum(cp.norm(X[1:] - X[:-1], axis=1))), [con, tr]); pr.solve(solver=cp.CLARABEL)
y = np.zeros(M); y[keep] = con.dual_value
print(f"  SOCP value {pr.value:.6f} (length {length(P):.6f}); trust duals max {np.abs(tr.dual_value).max():.2e}; "
      f"y.rhs = {y[keep] @ rhs[keep]:.6f}")
# normalise: coefficient of the base support = 1 in each triangle inequality (lambda_base)
lam_base = [c for c in F.circuits][0][1][0]; B = [c for c in F.circuits][0][2]
print("  circuit lambda", np.round(F.circuits[0][1], 4), "B", round(B, 5), "normals deg", np.round(D(F.phi), 2))
nu = y * F.circuits[0][1][0] * 0 + y            # raw
sig = np.flatnonzero(y > 1e-6 * y.max())
blocks = []; s = sig[0]; p = sig[0]
for j in sig[1:]:
    if j > p + 3: blocks.append((s, p)); s = j
    p = j
blocks.append((s, p)); step = 360 / M
for a, b in blocks:
    m = y[a:b + 1].sum()
    print(f"  t in [{D(t[a]):8.3f}, {D(t[b]):8.3f}]  mass {m:.5f}  " + ("atom" if b - a < 6 else f"mean density {m / np.radians((b - a + 1) * step):.4f}/rad"))

