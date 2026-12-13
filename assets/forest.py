"""README banner: a thin-triangle forest with Zalgaller's escape path (run from the repo root)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from zalgaller import curve, phi, psi

OUT = os.path.dirname(os.path.abspath(__file__))
a, b = np.radians(19), np.radians(27)                  # end angles of the long side: inside the theorem's region
ka, kb = 1 / np.tan(a), 1 / np.tan(b)
tri = np.array([[0, 0], [ka + kb, 0], [ka, 1]])
rng = np.random.default_rng(3)

fig, ax = plt.subplots(figsize=(8, 2.6))
ax.add_patch(Polygon(tri, closed=True, facecolor="#eef6e8", edgecolor="#5b7a3a", lw=1.5, zorder=0))


def inside(p, margin):
    """Point inside the triangle, at distance > margin from every side."""
    x, y = p
    return min(y, x * np.sin(a) - y * np.cos(a), (ka + kb - x) * np.sin(b) - y * np.cos(b)) > margin


def tree(x, y, s, shade):
    green = ["#2e7d32", "#388e3c", "#43a047", "#558b2f"][shade]
    ax.add_patch(Polygon([[x - 0.012 * s, y], [x + 0.012 * s, y], [x + 0.012 * s, y + 0.03 * s],
                          [x - 0.012 * s, y + 0.03 * s]], color="#6d4c41", zorder=3 - y))
    for k, (w, h0) in enumerate(((0.07, 0.03), (0.055, 0.075), (0.04, 0.115))):
        ax.add_patch(Polygon([[x - w * s, y + h0 * s], [x + w * s, y + h0 * s], [x, y + (h0 + 0.075) * s]],
                             color=green, zorder=3 - y + 0.001 * k))


trees = []
for _ in range(4000):
    p = np.array([rng.uniform(0, ka + kb), rng.uniform(0, 0.85)])
    s = rng.uniform(0.75, 1.15)
    if inside(p, 0.012) and inside(p + [0, 0.19 * s], 0.0) and all(np.hypot(*(p - q) * [1, 1.6]) > 0.115 for q, _ in trees):
        trees.append((p, s))
for p, s in sorted(trees, key=lambda t: -t[0][1]):
    tree(p[0], p[1], s, rng.integers(4))

# Zalgaller's curve, centred under the apex, drawn as the hiker's path
P = curve(400) + np.array([ka - 0.5 / np.cos(phi), 0.0])
ax.plot(*P.T, color="white", lw=5, zorder=50, solid_capstyle="round")
ax.plot(*P.T, color="#268bd2", lw=2.4, zorder=51, solid_capstyle="round")
ax.plot(*P[0], "o", color="#dc322f", ms=7, zorder=52)
ax.annotate("start anywhere, face any way:\nthis path always gets you out", P[0], (P[0][0] + 0.55, 0.62),
            fontsize=9, color="#073642", zorder=60,
            arrowprops=dict(arrowstyle="-", color="#586e75", lw=0.8))
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-0.05, ka + kb + 0.05); ax.set_ylim(-0.04, 1.04)
fig.savefig(os.path.join(OUT, "forest.png"), dpi=200, bbox_inches="tight", transparent=False, facecolor="white")
print("wrote", os.path.join(OUT, "forest.png"), len(trees), "trees")
