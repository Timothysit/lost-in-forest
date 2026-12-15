"""Figures for the paper (run from the repo root: .venv/bin/python paper/figures.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import warnings; warnings.filterwarnings("ignore")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lif.zalgaller import curve, phi, psi
from lif.truncated import pieces, from_ae

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
os.makedirs(OUT, exist_ok=True)


def _modern_style():
    """sciplotlib's 'modern' stylesheet: the installed package if available, else a local checkout
    (set SCIPLOTLIB_DIR to override the default ~/sciplotlib)."""
    try:
        from sciplotlib import style as spstyle
        return spstyle.get_style("modern")
    except ImportError:
        root = os.environ.get("SCIPLOTLIB_DIR", os.path.expanduser("~/sciplotlib"))
        return os.path.join(root, "sciplotlib", "stylesheets", "modern.mplstyle")


plt.style.use(_modern_style())
# solarized accents, as in the modern style's colour cycle
INK, MUTED, ACC, ACC2 = "#000000", "#93939c", "#268bd2", "#dc322f"
LIGHT = "#d6e9f8"
plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
                     "axes.titlesize": 9, "legend.fontsize": 7, "savefig.bbox": "tight"})
D = np.degrees


def fig_curve():
    """Zalgaller's curve inside the thin triangle T(20, 30) of height 1."""
    a, b = np.radians(20), np.radians(30)
    ka, kb = 1 / np.tan(a), 1 / np.tan(b)
    P = curve(400)
    shift = np.array([ka - 0.5 / np.cos(phi), 0.0])        # centre the curve under the apex
    fig, ax = plt.subplots(figsize=(5.2, 1.7))
    ax.fill([0, ka + kb, ka], [0, 0, 1], color=LIGHT, lw=0)
    ax.plot([0, ka + kb, ka, 0], [0, 0, 1, 0], color=MUTED, lw=0.8)
    ax.plot(*(P + shift).T, color=ACC, lw=1.6)
    A = np.array([1 / np.cos(phi), 0]) + shift; B = shift; C = np.array([np.tan(psi), 1]) + shift
    for name, pt, off in (("B", B, (-0.12, -0.12)), ("A", A, (0.04, -0.12)), ("C", C, (0.04, 0.03))):
        ax.plot(*pt, "o", color=INK, ms=2.5); ax.text(pt[0] + off[0], pt[1] + off[1], name)
    ax.text(0.15, 0.04, r"$\alpha$"); ax.text(ka + kb - 0.35, 0.04, r"$\beta$")
    ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(os.path.join(OUT, "curve.pdf"))


def fig_region():
    """The region of Theorem A in the (alpha, beta) plane, with the sharpness boundaries."""
    twophi, twopsi = D(2 * phi), D(2 * psi)
    fig, ax = plt.subplots(figsize=(3.4, 3.2))
    poly = np.array([[0, 0], [twophi, 0], [twophi, twopsi - twophi], [twopsi - twophi, twophi], [0, twophi]])
    ax.fill(*poly.T, color=LIGHT, lw=0)
    ax.plot([twophi, twophi], [0, twopsi - twophi], color=ACC2, lw=1.4)
    ax.plot([0, twopsi - twophi], [twophi, twophi], color=ACC2, lw=1.4, label=r"arc boundary $2\varphi$ (Prop. S)")
    ax.plot([twophi, twopsi - twophi], [twopsi - twophi, twophi], color=ACC, lw=1.6,
            label=r"corner boundary $\alpha+\beta=2\psi$ (Prop. C)")
    ax.plot([0, 45], [0, 45], color=MUTED, lw=0.6, ls=":")
    ax.plot(D(psi), D(psi), "o", color=INK, ms=3)
    ax.annotate(r"isosceles limit $\psi=27.56^\circ$", (D(psi), D(psi)), (30.5, 36.5), fontsize=8,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    ax.text(9, 10, r"$E(T)=\zeta w$", color=INK)
    # Theorem P: s = a + b >= 2 psi, max(a, b) <= 2 t1(s), 2 sin t1 = cos s
    ss = np.linspace(2 * psi, np.radians(59.24913), 200)
    t1 = np.arcsin(np.cos(ss) / 2)
    edge = np.c_[D(2 * t1), D(ss - 2 * t1)]                      # beta = s - 2 t1 side (alpha = 2 t1)
    P2 = np.vstack([edge, edge[::-1, ::-1]])
    ax.fill(*P2.T, color="#e1e2f3", lw=0)
    ax.plot(*P2.T, color="#6c71c4", lw=1.0, label=r"Theorem 3: $E(T)=L(\alpha+\beta)\,w$")
    ax.plot(D(np.radians(29.6246)), D(np.radians(29.6246)), "o", color="#6c71c4", ms=2.5)
    ax.set_xlim(0, 45); ax.set_ylim(0, 45)
    ax.set_xlabel(r"$\alpha$ (degrees)"); ax.set_ylabel(r"$\beta$ (degrees)")
    ax.legend(loc="upper left", fontsize=7, frameon=False, bbox_to_anchor=(0.0, 1.17))
    fig.savefig(os.path.join(OUT, "region.pdf"))


def fig_truncated():
    """Zalgaller's curve and the certified truncated caliper for T(30, 30)."""
    g = np.radians(30)
    x = from_ae(1.032796, 0.091429, g)
    pts, arcs, L = pieces(x)
    a, t1, t2, cx, cy = x
    def draw(xx, color, lw, ls="-"):
        a, t1, t2, cx, cy = xx
        th = np.linspace(t1, t2, 100)
        arcB = np.c_[np.cos(th), np.sin(th)]
        arcA = np.c_[a - np.cos(th[::-1]), np.sin(th[::-1])]
        path = np.vstack([[a, 0], arcB, [cx, cy], [a - cx, cy], arcA, [0, 0]])
        ax.plot(*path.T, color=color, lw=lw, ls=ls)
    fig, ax = plt.subplots(figsize=(4.2, 1.4))
    k = 1 / np.tan(g); s = k - a / 2
    ax.plot(np.array([0, 2 * k, k, 0]) - s, [0, 0, 1, 0], color=MUTED, lw=0.8)
    draw(from_ae(1 / np.cos(phi), 0.0, g), MUTED, 1.0, "--")
    draw(x, ACC, 1.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-s - 0.05, 2 * k - s + 0.05); ax.set_ylim(-0.05, 1.08)
    fig.savefig(os.path.join(OUT, "truncated.pdf"))


def fig_trapezoids():
    """Trapezoid map: Corollary G (E = zeta), Proposition N (E < zeta), undecided."""
    import re
    lines = open("results/logs/trapezoid_map.log").read().splitlines()
    und = {tuple(map(float, l.split()[:3])) for l in lines if l.startswith("   ")}
    thm = set()
    for l in open("results/logs/nonconvex_cert.log"):
        if l.startswith("b="):
            kv = dict(x.rstrip(":").split("=") for x in l.split()[:3])
            thm.add((float(kv["b"]), float(kv["l"]), float(kv["x1"])))
    from lif.freeness import classify, width_side
    pts = []
    for b in (2.5, 3.0, 3.5, 3.9, 4.5, 5.5, 7.0):
        for l in (0.0, 0.3, 0.8, 1.5, 2.2):
            for x1 in np.round(np.linspace(0, b - l, 13), 4):
                V = [(0, 0), (b, 0), (x1 + l, 1), (x1, 1)] if l > 0 else [(0, 0), (b, 0), (x1, 1)]
                if abs(width_side(V)[1] - 1) > 1e-9:
                    continue
                key = (b, l, x1)
                centred = abs(x1 - (b - l) / 2) < 1e-9
                xa, xb = max(x1, b - x1 - l), min(x1, b - x1 - l)          # leg runs, larger first
                t_pp = 3 <= b <= 3.8 and l >= 0.3 and xb >= 0.8 and l + xb >= 1.7 and l > 0   # Theorem T''
                if key in thm or (centred and 3 <= b <= 3.9 and 0.3 <= l <= b - 1.6) or t_pp:
                    cat = 3                           # Theorem T or T' (isosceles family)
                elif key in und:
                    cat = 1 if l == 0 else 2          # triangles left undecided by the map are Prop. C cases
                else:
                    g, nz = classify(b, x1, x1 + l)
                    cat = 0 if g else 1
                pts.append((b, l, (x1 + l / 2) / b, cat))
    pts = np.array(pts)
    fig, axs = plt.subplots(1, 5, figsize=(7.0, 1.9), sharey=True)
    cols = {0: ACC, 1: ACC2, 2: MUTED, 3: INK}
    labs = {0: "E = ζw (Cor. G, G′)", 3: "E = ζw (trapezoid theorems, §9)", 1: "E < ζw (Prop. N or C)", 2: "undecided"}
    done = set()
    for ax, l in zip(axs, (0.0, 0.3, 0.8, 1.5, 2.2)):
        sel = pts[np.isclose(pts[:, 1], l)]
        for c in (0, 1, 2, 3):
            s = sel[sel[:, 3] == c]
            if not len(s):
                continue
            ax.scatter(s[:, 2], s[:, 0], s=14 if c == 3 else 9, color=cols[c], marker="D" if c == 3 else "o",
                       label=None if c in done else labs[c], lw=0)
            done.add(c)
        ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0", "0.5", "1"]); ax.set_xlim(-0.05, 1.05); ax.set_title(f"top length {l}", fontsize=8); ax.set_xlabel("top centre / b", fontsize=8)
    axs[0].set_ylabel("base length b"); fig.subplots_adjust(wspace=0.3)
    h, lab = [], []
    for a in axs:
        for hh, ll in zip(*a.get_legend_handles_labels()):
            h.append(hh); lab.append(ll)
    order = [lab.index(labs[c]) for c in (0, 3, 1, 2) if labs[c] in lab]
    fig.legend([h[i] for i in order], [lab[i] for i in order], loc="upper center", ncol=4, fontsize=7,
               frameon=False, bbox_to_anchor=(0.5, 1.12))
    fig.savefig(os.path.join(OUT, "trapezoids.pdf"))


if __name__ == "__main__":
    fig_curve(); fig_region(); fig_truncated(); fig_trapezoids()
    print("figures written to", OUT)
