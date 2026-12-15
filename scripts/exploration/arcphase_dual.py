"""Step 2 past the arc boundary (§16): the dual measure at the optimum of T(alpha, beta), beta = 2 phi + d.
1. Optimise the kinked caliper exactly (arcphase_family.build with V on the segment A - u(tau)), all of a, tau, C, a0 free.
2. Polyline it finely, polish with the SCP optimiser, and solve the linearised SOCP; its multipliers are the
   discretised calibration measure. Printed as blocks of source directions with their masses / densities."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cvxpy as cp, warnings; warnings.filterwarnings("ignore")
from scipy.optimize import minimize
from arcphase_family import build, zalgaller_x, escape_length, u, phi, psi, ZETA
from lif.escape import polygon, linearise, margin_ratio, length, optimise

D = np.radians; Dg = np.degrees
al_d = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
d_d = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
al, be = D(al_d), 2 * phi + D(d_d)
z = zalgaller_x()


def xof(y):                      # y = (a, tau, cx, cy, a0); V = midpoint of A - u(tau) (on the segment)
    a, tau, cx, cy, a0 = y
    V = (np.array([a, 0.0]) + u(tau)) / 2
    return np.array([a, V[0], V[1], tau, cx, cy, a0])


y0 = np.array([z[0], be - phi, z[4], z[5], z[6]])
f = lambda y: escape_length(xof(y), al, be, M=40000, refine=8)
best = None
for k in range(4):
    r = minimize(f, y0 if best is None else best.x, method="Nelder-Mead",
                 options=dict(xatol=1e-12, fatol=1e-15, maxiter=5000, maxfev=5000, adaptive=True))
    if best is None or r.fun < best.fun: best = r
y = best.x
gain = escape_length(xof(y), al, be) - ZETA
print(f"T({al_d}, 2phi+{d_d}): kinked caliper optimum gain {gain:+.6e}; a {y[0]:.8f} (Zalg {z[0]:.8f}), "
      f"tau - phi {Dg(y[1] - phi):.5f} deg (beta - 2phi = {d_d}), C ({y[2]:.7f}, {y[3]:.7f}), a0 {y[4]:.8f}", flush=True)

# polyline of the exact optimum, scaled to escape
c = build(xof(y))
a, tau, cx, cy, a0 = y
n = 160
thB = np.linspace(tau, np.pi / 2 - 2 * psi, n); arcB = np.c_[np.cos(thB), np.sin(thB)]
thA = np.linspace(np.pi / 2 + 2 * psi, np.pi - phi, n); arcA = np.array([a0, 0]) + np.c_[np.cos(thA), np.sin(thA)]
P = np.vstack([[a, 0], arcB, [cx, cy], arcA, [0, 0]])
ka, kb = 1 / np.tan(al), 1 / np.tan(be)
for name, V in (("T(alpha,beta)", [(0, 0), (ka + kb, 0), (ka, 1)]), ("T(beta,alpha)", [(0, 0), (kb + ka, 0), (kb, 1)])):
    print(f"  orientation check {name}: margin ratio {margin_ratio(P, polygon(V), 200000)[0]:.8f}")
r1 = margin_ratio(P, polygon([(0, 0), (ka + kb, 0), (ka, 1)]), 200000)[0]
r2 = margin_ratio(P, polygon([(0, 0), (kb + ka, 0), (kb, 1)]), 200000)[0]
Vt = [(0, 0), (ka + kb, 0), (ka, 1)] if r1 >= r2 else [(0, 0), (kb + ka, 0), (kb, 1)]
F = polygon(Vt)
M = 7200
P, hist = optimise(P / max(r1, r2), F, M=M, iters=300, active=0.02, trust=0.005)
print(f"  polished polyline ({len(P)} pts): length {length(P):.8f} (exact optimum {c.length / (c.length / (ZETA + gain)):.8f})")
t = np.linspace(0, 2 * np.pi, M, endpoint=False)
A_, rhs, val = linearise(P, F, t)
keep = val <= 1 + 1e-3
X = cp.Variable((len(P), 2))
con = A_[keep] @ cp.vec(X, order="C") >= rhs[keep]
tr = cp.abs(X - P) <= 1e-3
pr = cp.Problem(cp.Minimize(cp.sum(cp.norm(X[1:] - X[:-1], axis=1))), [con, tr]); pr.solve(solver=cp.CLARABEL)
yv = np.zeros(M); yv[keep] = con.dual_value
print(f"  SOCP value {pr.value:.8f}; trust duals max {np.abs(tr.dual_value).max():.1e}")
lam = F.circuits[0][1]
print("  circuit lambda", np.round(lam, 5), " normals (deg)", np.round(Dg(F.phi), 3))
sig = np.flatnonzero(yv > 1e-6 * yv.max())
blocks = []; s = sig[0]; p_ = sig[0]
for j in sig[1:]:
    if j > p_ + 3: blocks.append((s, p_)); s = j
    p_ = j
blocks.append((s, p_)); step = 360 / M
for a_, b_ in blocks:
    m = yv[a_:b_ + 1].sum()
    print(f"  t in [{Dg(t[a_]):9.4f}, {Dg(t[b_]):9.4f}]  mass {m:.6f}  " +
          ("atom" if b_ - a_ < 6 else f"mean density {m / np.radians((b_ - a_ + 1) * step):.5f}/rad"))
