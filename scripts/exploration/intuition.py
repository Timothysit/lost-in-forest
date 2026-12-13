"""Intuition plots for Bellman's lost-in-a-forest problem."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
from scipy.optimize import minimize

FOREST, EDGE = "#DCEBD9", "#4E7D4A"
BAD, GOOD, INK = "#D1495B", "#1F6FB2", "#222222"
PHI = np.linspace(0, 2 * np.pi, 2881)[:-1]


def unit(a):
    return np.stack([np.cos(a), np.sin(a)], -1)


def support(P, phi):
    """Support function of point set P in directions phi."""
    return (unit(phi) @ P.T).max(-1)


def width_curve(P):
    """Width of the narrowest strip containing P, per strip-normal direction."""
    return support(P, PHI) + support(P, PHI + np.pi)


FINE = np.linspace(0, 2 * np.pi / 3, 240001)


def tri_side_curve(P, phi=None):
    """Side of the smallest equilateral triangle containing P, per orientation."""
    phi = PHI if phi is None else phi
    alt = sum(support(P, phi + k * 2 * np.pi / 3) for k in range(3))
    return alt * 2 / np.sqrt(3)


def rot(P, a):
    c, s = np.cos(a), np.sin(a)
    return P @ np.array([[c, s], [-s, c]])


def zigzag(s, m, a, b):
    P = [np.zeros(2)]
    for L, ang in [(s, a), (m, -b), (s, a)]:
        P.append(P[-1] + L * unit(ang))
    return np.array(P)


def best_zigzag():
    """Shortest symmetric 3-segment zigzag that does not fit in a unit triangle."""
    best = None
    for x0 in [(0.33, 0.33, 0.5, 0.5), (0.3, 0.4, 0.3, 0.8), (0.35, 0.3, 0.7, 0.3)]:
        r = minimize(lambda x: 2 * x[0] + x[1], x0, method="SLSQP",
                     constraints=[{"type": "ineq",
                                   "fun": lambda x: tri_side_curve(zigzag(*x), FINE).min() - 1}],
                     bounds=[(0.05, 1), (0.05, 1), (0, 1.5), (0, 1.5)])
        if r.success and (best is None or r.fun < best.fun):
            best = r
    return zigzag(*best.x), best.fun


def length(P):
    return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def draw_path(ax, P, color, lw=2.6, **kw):
    ax.plot(P[:, 0], P[:, 1], color=color, lw=lw, solid_capstyle="round",
            solid_joinstyle="round", **kw)
    ax.plot(*P[0], "o", color=color, ms=5)


def clean(ax, title):
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=10.5, color=INK, pad=6)


def in_strip(P):
    """Rotate/translate P into its tightest horizontal strip, bottom at y=0."""
    w = width_curve(P); i = w.argmin()
    Q = rot(P, np.pi / 2 - PHI[i])          # tightest normal -> +y
    Q = Q - [Q[:, 0].mean(), Q[:, 1].min()]
    return Q, w[i]


def strip_panel(ax, paths, title):
    ax.axhspan(0, 1, color=FOREST); ax.axhline(0, color=EDGE, lw=1.5); ax.axhline(1, color=EDGE, lw=1.5)
    x = -1.9
    for P, col, lab in paths:
        Q, w = in_strip(P)
        Q = Q + [x - Q[:, 0].min(), (1 - w) / 2 if w < 1 else 0]
        draw_path(ax, Q, col)
        ax.text(Q[:, 0].mean(), -0.22, lab, ha="center", va="top", fontsize=8.5, color=col)
        x = Q[:, 0].max() + 0.5
    ax.set_xlim(-2.1, max(x, 2.1)); ax.set_ylim(-0.75, 1.3)
    clean(ax, title)


fig = plt.figure(figsize=(13, 12.5), layout="constrained")
subfigs = fig.subfigures(3, 1, hspace=0.06)
axs = np.array([sf.subplots(1, 3) for sf in subfigs])
for sf, lab in zip(subfigs, ["A   Circular forest (diameter 1)", "B   Infinite strip (width 1)",
                             "C   Equilateral triangle (side 1)"]):
    sf.suptitle(lab, x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
rng = np.random.default_rng(3)

# ---------- Row 1: circular forest, diameter 1 ----------
def walker_panel(ax, P, title, n=14):
    ax.add_patch(Circle((0, 0), 0.5, fc=FOREST, ec=EDGE, lw=1.5))
    stuck = 0
    for _ in range(n):
        r, t = 0.5 * np.sqrt(rng.random()), rng.random() * 2 * np.pi
        Q = rot(P, rng.random() * 2 * np.pi) + r * unit(t)
        # densify to find the exit point
        D = np.concatenate([np.linspace(Q[i], Q[i + 1], 200) for i in range(len(Q) - 1)])
        out = np.where(np.linalg.norm(D, axis=1) > 0.5)[0]
        if len(out):
            D = D[: out[0] + 1]
            ax.plot(D[:, 0], D[:, 1], color=GOOD, lw=1.3, alpha=.75)
            ax.plot(*D[-1], "o", color=GOOD, ms=3.5)
        else:
            stuck += 1
            ax.plot(D[:, 0], D[:, 1], color=BAD, lw=2.4)
        ax.plot(*D[0], ".", color=INK, ms=4)
    ax.set_xlim(-.7, .7); ax.set_ylim(-.7, .7)
    clean(ax, title)
    return stuck

line = lambda L: np.array([[0, 0], [L, 0]])
walker_panel(axs[0, 0], line(0.6), "Straight walk, length 0.6\nred walkers are still inside: it FITS, so it fails")
walker_panel(axs[0, 1], line(1.0), "Straight walk, length 1 (= diameter)\nno way to place it inside: everyone escapes")
bent = np.array([[0, 0], [0.5, 0], [0.5 + 0.5 * np.cos(2.0), 0.5 * np.sin(2.0)]])
ax = axs[0, 2]
ax.add_patch(Circle((0, 0), 0.5, fc=FOREST, ec=EDGE, lw=1.5))
draw_path(ax, bent - bent.mean(0) + [0.03, 0.0], BAD)
draw_path(ax, line(1.0) - [0.5, 0.62], GOOD)
ax.text(0, -0.69, "same length 1, straight: does not fit", ha="center", fontsize=8.5, color=GOOD)
ax.set_xlim(-.7, .7); ax.set_ylim(-.75, .7)
clean(ax, "Bending wastes reach: a bent walk of length 1\ncurls up and fits inside (fails)")

# ---------- Row 2: infinite strip, width 1 ----------
def vee(leg, apex):  # V with two legs and given apex angle
    return np.array([leg * unit(np.pi / 2 + apex / 2), [0, 0], leg * unit(np.pi / 2 - apex / 2)])

L_shape = vee(np.sqrt(2), np.pi / 2)
V_eq = vee(2 / np.sqrt(3), np.pi / 3)
V_short = vee(1.0, np.pi / 3)
strip_panel(axs[1, 0], [(line(3.0), BAD, "straight, any length"), (V_short, BAD, "V, length 2.00")],
            "Strip forest: these can be turned to lie inside\n(fit = you might walk parallel to the edges)")
strip_panel(axs[1, 1], [(L_shape, GOOD, "L, length 2.83"), (V_eq, GOOD, "V, length 2.31")],
            "These touch both edges even at their\nnarrowest orientation: guaranteed escape")
ax = axs[1, 2]
deg = np.degrees(PHI[:1440])
for P, col, lab in [(V_short, BAD, "V 2.00"), (V_eq, GOOD, "V 2.31"), (L_shape, "#7A5195", "L 2.83")]:
    ax.plot(deg, width_curve(P)[:1440], color=col, lw=2, label=lab)
ax.axhline(1, color=EDGE, lw=1.5, ls="--"); ax.text(178, 0.9, "strip width", ha="right", va="top", fontsize=8.5, color=EDGE)
ax.set_xlabel("orientation of the path (deg)"); ax.set_ylabel("span of path across the strip")
ax.set_xlim(0, 180); ax.set_ylim(0, 2.1); ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=3)
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Escape path = curve never dips below the dashed line\n(its lowest point is the path's 'width')", fontsize=10.5, color=INK)

# ---------- Row 3: equilateral triangle, side 1 ----------
TRI = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2]])
Z, zlen = best_zigzag()
print("optimised zigzag length:", zlen, " Besicovitch:", np.sqrt(27 / 28))

def tight_triangle(P):
    s = tri_side_curve(P); i = s.argmin(); phi = PHI[i]
    n = [unit(phi + k * 2 * np.pi / 3) for k in range(3)]
    h = [support(P, np.array([phi + k * 2 * np.pi / 3]))[0] for k in range(3)]
    V = [np.linalg.solve(np.array([n[a], n[b]]), [h[a], h[b]]) for a, b in [(0, 1), (1, 2), (2, 0)]]
    return np.array(V), s[i]

def tri_panel(ax, P, col, title, shrink_note=None):
    V, side = tight_triangle(P)
    # rotate so the tight triangle sits flat, then scale-free placement
    a = np.arctan2(*(V[1] - V[0])[::-1]); c = V.mean(0)
    Vr, Pr = rot(V - c, -a), rot(P - c, -a)
    if Vr[:, 1].max() < -Vr[:, 1].min():
        Vr, Pr = -Vr, -Pr
    U = TRI - TRI.mean(0)                       # the unit forest, same centroid
    ax.add_patch(Polygon(U, fc=FOREST, ec=EDGE, lw=1.5))
    ax.add_patch(Polygon(Vr, fc="none", ec=col, lw=1.3, ls="--"))
    draw_path(ax, Pr, col)
    ax.set_xlim(-.65, .65); ax.set_ylim(-.42, .68)
    clean(ax, title)
    return side

s1 = tri_panel(axs[2, 0], line(zlen), BAD,
               f"Straight walk, length {zlen:.3f}\nfits (dashed: smallest triangle around it)")
s2 = tri_panel(axs[2, 1], Z, GOOD,
               f"Zigzag, same length {zlen:.3f}\nneeds the whole forest: cannot fit")
ax = axs[2, 2]
deg = np.degrees(PHI[:960])
ax.plot(deg, tri_side_curve(line(zlen))[:960], color=BAD, lw=2, label="straight")
ax.plot(deg, tri_side_curve(Z)[:960], color=GOOD, lw=2, label="zigzag")
ax.axhline(1, color=EDGE, lw=1.5, ls="--"); ax.text(62, 0.995, "forest side", ha="center", va="top", fontsize=8.5, color=EDGE)
ax.set_xlabel("orientation of the path (deg)"); ax.set_ylabel("side of smallest triangle containing path")
ax.set_xlim(0, 120); ax.set_ylim(0.9, 1.2); ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=2)
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Same length, but the zigzag never needs\nless than a full-size triangle", fontsize=10.5, color=INK)
print("tight sides: line", s1, "zigzag", s2)

fig.suptitle("Lost in a forest: a walk guarantees escape exactly when it cannot be placed inside the forest\n"
             "red = fits inside somewhere (fails)      blue = fits nowhere (escapes)", fontsize=13.5)
fig.savefig("results/figures/intuition.png", dpi=150, facecolor="white")
