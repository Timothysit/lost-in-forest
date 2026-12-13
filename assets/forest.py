"""README banner: a thin-triangle forest with Zalgaller's escape path (run from the repo root)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from lif.zalgaller import curve, phi, psi

OUT = os.path.dirname(os.path.abspath(__file__))
a, b = np.radians(19), np.radians(27)                  # end angles of the long side: inside the theorem's region
ka, kb = 1 / np.tan(a), 1 / np.tan(b)
tri = np.array([[0, 0], [ka + kb, 0], [ka, 1]])
rng = np.random.default_rng(3)

fig, ax = plt.subplots(figsize=(8, 2.6))
ax.add_patch(Polygon(tri, closed=True, facecolor="#f1f8e9", edgecolor="#7cb342", lw=1.5, zorder=0))


def inside(p, margin):
    """Point inside the triangle, at distance > margin from every side."""
    x, y = p
    return min(y, x * np.sin(a) - y * np.cos(a), (ka + kb - x) * np.sin(b) - y * np.cos(b)) > margin


def tree(x, y, s, shade):
    """Flat two-tone pine: one triangle split down the middle, on a short stem."""
    light, dark = [("#8bc34a", "#689f38"), ("#66bb6a", "#43a047"), ("#4caf50", "#2e7d32")][shade]
    z = 3 - y
    ax.plot([x, x], [y, y + 0.035 * s], color="#8d6e63", lw=1.6 * s, solid_capstyle="butt", zorder=z)
    base, top, w = y + 0.03 * s, y + 0.19 * s, 0.055 * s
    ax.add_patch(Polygon([[x - w, base], [x, base], [x, top]], color=light, lw=0, zorder=z + 0.001))
    ax.add_patch(Polygon([[x, base], [x + w, base], [x, top]], color=dark, lw=0, zorder=z + 0.001))


trees = []
for _ in range(4000):
    p = np.array([rng.uniform(0, ka + kb), rng.uniform(0, 0.85)])
    s = rng.uniform(0.75, 1.15)
    if inside(p, 0.012) and inside(p + [0, 0.19 * s], 0.0) and all(np.hypot(*(p - q) * [1, 1.6]) > 0.12 for q, _ in trees):
        trees.append((p, s))
for p, s in sorted(trees, key=lambda t: -t[0][1]):
    tree(p[0], p[1], s, rng.integers(3))

# Zalgaller's curve, centred under the apex, drawn as the hiker's path
P = curve(400) + np.array([ka - 0.5 / np.cos(phi), 0.0])
ax.plot(*P.T, color="white", lw=5, zorder=50, solid_capstyle="round")
ax.plot(*P.T, color="#268bd2", lw=2.4, zorder=51, solid_capstyle="round")
# start: a ringed dot at A; end: an arrowhead at B
ax.plot(*P[0], "o", ms=7.5, mfc="white", mec="#268bd2", mew=2.0, zorder=53)
d = (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2])        # direction of the final straight segment
nrm = np.array([-d[1], d[0]])
tip = P[-1] + 0.03 * d
ax.add_patch(Polygon([tip, tip - 0.14 * d + 0.06 * nrm, tip - 0.14 * d - 0.06 * nrm], color="#268bd2",
                     lw=0, zorder=54))
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-0.05, ka + kb + 0.05); ax.set_ylim(-0.08, 1.04)
fig.savefig(os.path.join(OUT, "forest.png"), dpi=200, bbox_inches="tight", transparent=False, facecolor="white")
print("wrote", os.path.join(OUT, "forest.png"), len(trees), "trees")
