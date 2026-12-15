"""Step 2 (§16): tight set of the escape condition at the fully optimised kinked caliper (a, tau, C, a0 free).
Lists every local minimum of F - 1 below a threshold outside the two arc windows, with the supporting feature of
each of the three slots (vertex name or arc)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from arcphase_family import build, zalgaller_x, escape_length, Fmin, Curve, u, phi, psi, ZETA

D = np.radians; Dg = np.degrees
al, be = D(10.0), 2 * phi + D(2.0)
z = zalgaller_x()


def xof(y):
    a, tau, cx, cy, a0 = y
    V = (np.array([a, 0.0]) + u(tau)) / 2
    return np.array([a, V[0], V[1], tau, cx, cy, a0])


f = lambda y: escape_length(xof(y), al, be, M=60000, refine=10)
best = None
for k in range(6):
    r = minimize(f, np.array([z[0], be - phi, z[4], z[5], z[6]]) if best is None else best.x, method="Nelder-Mead",
                 options=dict(xatol=1e-13, fatol=1e-16, maxiter=6000, maxfev=6000, adaptive=True))
    if best is None or r.fun < best.fun - 1e-16: best = r
    else: break
y = best.x
print(f"optimum gain {escape_length(xof(y), al, be) - ZETA:+.7e}; a-a_Z {y[0]-z[0]:+.2e}, tau-phi {Dg(y[1]-phi):.5f}, "
      f"C-C_Z ({y[2]-z[4]:+.2e}, {y[3]-z[5]:+.2e}), a0-a_Z {y[4]-z[6]:+.2e}")
c = build(xof(y)); m = Fmin(c, al, be)
P = c.P / m; arcs = [(cc / m, r_ / m, lo, hi) for cc, r_, lo, hi in c.arcs]; cs = Curve(P, arcs, c.length / m)
names = ["A", "V", "u(tau)", "T2", "C", "T3", "T4", "B"]
s = al + be; p, q = np.sin(be) / s and np.sin(be) / np.sin(s), np.sin(al) / np.sin(s)
F = lambda t: cs.h(t) + p * cs.h(t + np.pi + al) + q * cs.h(t + np.pi - be) - 1


def feature(d):
    U = np.array([np.cos(d), np.sin(d)]); vals = P @ U; k = int(np.argmax(vals)); best_v, name = vals[k], names[k]
    for j, (cc, rr, lo, hi) in enumerate(arcs):
        if np.mod(d - lo, 2 * np.pi) <= hi - lo and U @ cc + rr > best_v + 1e-12: best_v, name = U @ cc + rr, ["arcB", "arcA"][j]
    return name


t = np.linspace(0, 2 * np.pi, 1440000, endpoint=False); fv = F(t)
loc = np.flatnonzero((fv <= np.roll(fv, 1)) & (fv <= np.roll(fv, -1)) & (fv < 1e-6))
win = [(y[1], np.pi / 2 - 2 * psi), (np.pi / 2 + 2 * psi, np.pi - phi)]
seen = []
print("isolated near-tight directions (F - 1 < 1e-6) outside the arc windows:")
for k in loc:
    th = t[k] % (2 * np.pi)
    if any(lo - 1e-4 <= th <= hi + 1e-4 for lo, hi in win) or abs(th - 1.5 * np.pi) < 1e-4: continue
    if any(abs(th - x0) < D(0.02) for x0 in seen): continue
    seen.append(th)
    rr = minimize_scalar(lambda x: F(np.array([x]))[0], bounds=(th - 1e-5, th + 1e-5), method="bounded", options=dict(xatol=1e-15))
    th = rr.x
    print(f"   {Dg(th) % 360:10.5f}  F-1 {rr.fun:+.2e}  slots: {feature(th)}, {feature(th + np.pi + al)}, {feature(th + np.pi - be)}")
print("arc windows (deg):", [(round(Dg(a_), 4), round(Dg(b_), 4)) for a_, b_ in win], " phi", round(Dg(phi), 4))
