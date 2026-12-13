"""Strip forest: scan the V family, then see how much extra segments buy."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import minimize

FINE = np.linspace(0, np.pi, 20001)


def width(P):
    """Narrowest strip containing the points P (exact at hull-edge normals + fine grid)."""
    U = np.stack([np.cos(FINE), np.sin(FINE)], -1)
    pr = U @ P.T
    return (pr.max(-1) - pr.min(-1)).min()


def length(P):
    return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def best_polyline(n_seg, tries=30, seed=0):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(tries):
        x0 = rng.normal(size=2 * (n_seg + 1)) * 0.7
        r = minimize(lambda x: length(x.reshape(-1, 2)), x0, method="SLSQP",
                     constraints=[{"type": "ineq", "fun": lambda x: width(x.reshape(-1, 2)) - 1}],
                     options={"maxiter": 500})
        if width(r.x.reshape(-1, 2)) > 1 - 1e-6 and (best is None or r.fun < best.fun):
            best = r
    return best.x.reshape(-1, 2), best.fun


# V family: apex angle a, legs scaled so that width is exactly 1
a = np.radians(np.linspace(20, 150, 1301))
alt_apex, alt_base = np.cos(a / 2), np.sin(a)          # two altitudes of the hull, per unit leg
Vlen = 2 / np.minimum(alt_apex, alt_base)

fig, ax = plt.subplots(figsize=(7, 4.2), layout="constrained")
ax.plot(np.degrees(a), 2 / alt_base, color="#D1495B", lw=1.5, ls=":", label="V lying on one leg: far tip must reach the other edge")
ax.plot(np.degrees(a), 2 / alt_apex, color="#7A5195", lw=1.5, ls=":", label="V standing upright: apex must reach the other edge")
ax.plot(np.degrees(a), Vlen, color="#1F6FB2", lw=2.6, label="length needed (must satisfy both)")
i = Vlen.argmin()
ax.plot(np.degrees(a[i]), Vlen[i], "o", color="#1F6FB2")
ax.annotate(f"best V: {np.degrees(a[i]):.0f}°, length {Vlen[i]:.3f}", (np.degrees(a[i]), Vlen[i]),
            xytext=(66, 3.3), arrowprops=dict(arrowstyle="-", color="#444"), fontsize=10)
ax.set_xlabel("apex angle of the V (deg)"); ax.set_ylabel("total length needed to escape")
ax.set_ylim(2, 5); ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Every V that escapes a width-1 strip", fontsize=11)
fig.savefig("results/figures/v_scan.png", dpi=150, facecolor="white")

import sys
for n in ((2, 3, 4, 6) if "--poly" in sys.argv else ()):
    P, L = best_polyline(n)
    print(n, "segments: best length", round(L, 4))
