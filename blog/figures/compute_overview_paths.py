"""Compute the escape path for each solved shape in the overview figure, placed where it fits most tightly.

Writes blog/figures/overview_paths.json, read by make_fig_overview.py. Needs the project venv (cvxpy, scipy):
    .venv/bin/python blog/figures/compute_overview_paths.py

Placement: for each rotation t, a linear program finds the largest scale s and a shift d with s*R(t)*P + d inside
the polygon. The best s over all t is printed. For an optimal escape path s should be 1 (up to discretisation):
the path just fits the closed forest but not its interior. That doubles as a check on every path.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "blog/figures"))
from lif.zalgaller import curve as zalgaller_curve, ZETA                      # noqa: E402
from lif.escape import triangle, multistart, refine, escape_length            # noqa: E402
from lif.truncated import best_ae, triangle_V, pieces                         # noqa: E402

d2r = math.radians


def tri(a, b):   # same construction as make_fig_overview.tri
    x = math.tan(d2r(b)) / (math.tan(d2r(a)) + math.tan(d2r(b)))
    return np.array([(0, 0), (1, 0), (x, x * math.tan(d2r(a)))])


def halfplanes(V):
    V = np.asarray(V, float)
    """Outward normals n and offsets b of a CCW convex polygon: inside is n.x <= b."""
    E = np.roll(V, -1, 0) - V
    N = np.c_[E[:, 1], -E[:, 0]]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    return N, (N * V).sum(1)


def place(P, V, n_rot=1440):
    """Largest s and its placement (t, d) with s*R(t)*P + d inside polygon V."""
    N, b = halfplanes(V)
    def lp(t):
        c, s_ = math.cos(t), math.sin(t)
        Q = P @ np.array([[c, s_], [-s_, c]])                     # rotate by t
        A = np.vstack([np.c_[Q @ n, np.tile(n, (len(Q), 1))] for n in N])
        rhs = np.repeat(b, len(Q))
        r = linprog([-1, 0, 0], A_ub=A, b_ub=rhs, bounds=[(0, None), (None, None), (None, None)], method="highs")
        return (r.x[0], Q, r.x[1:]) if r.success else (0, Q, None)
    ts = np.linspace(0, 2 * math.pi, n_rot, endpoint=False)
    best = max(ts, key=lambda t: lp(t)[0])
    for step in (2 * math.pi / n_rot, 2 * math.pi / n_rot / 20):  # local refinement
        best = max(best + step * np.linspace(-1, 1, 21), key=lambda t: lp(t)[0])
    s, Q, d = lp(best)
    return s, s * Q + d


def truncated_polyline(x, n_arc=60):
    a, t1, t2, cx, cy = x
    A = np.array([a, 0.0])
    arcB = np.c_[np.cos(np.linspace(t1, t2, n_arc)), np.sin(np.linspace(t1, t2, n_arc))]
    th = np.linspace(math.pi - t2, math.pi - t1, n_arc)
    arcA = A + np.c_[np.cos(th), np.sin(th)]
    return np.vstack([A, arcB, [cx, cy], [a - cx, cy], arcA, [0.0, 0.0]])


SHAPES = {
    "square": np.array([(0, 0), (1, 0), (1, 1), (0, 1)]),
    "rect": np.array([(0, 0), (2.2, 0), (2.2, 1), (0, 1)]),
    "equi": tri(60, 60), "iso50": tri(50, 50), "gnomon": tri(36, 36),
    "thin": tri(18, 30), "thin_p": tri(28.5, 28.5),
    "trap": np.array([(0, 0), (3.5, 0), (2.35, 1), (1.15, 1)]),
}


def paths():
    Z = zalgaller_curve(80)
    out = {"square": np.array([(0, 0), (1, 1.0)]), "rect": Z.copy(), "trap": Z.copy()}
    out["thin"] = Z * SHAPES["thin"][2, 1]                     # scale to the triangle's width (its apex height)
    # equilateral triangle: Besicovitch's zigzag, the shortest symmetric 3-segment zigzag that can't fit
    src = (ROOT / "scripts/exploration/intuition.py").read_text()
    ns = {"__file__": str(ROOT / "scripts/exploration/intuition.py")}
    exec(src.split("def length(P):")[0], ns)                         # only the helper definitions, not the plots
    out["equi"], zl = ns["best_zigzag"]()
    print(f"zigzag length {zl:.6f}  (Besicovitch sqrt(27/28) = {math.sqrt(27 / 28):.6f})")
    # isosceles 50 and the golden gnomon: numerical optimum (polylines)
    for key, ang, nv, rounds in (("iso50", 50, (4, 5), 1), ("gnomon", 36, (8, 12), 2)):
        F = triangle(ang, ang)
        P = refine(multistart(F, n_vertices=nv, starts=6)[0][1], F, rounds=rounds)
        print(f"{key}: numerical escape length {escape_length(P, F):.6f} (base 1)")
        out[key] = P
    # slightly fatter thin triangle: truncated caliper (Theorem P), in height-1 units, then scaled
    g = d2r(28.5)
    x, _ = best_ae(triangle_V(g), g)
    h = SHAPES["thin_p"][2, 1]
    print(f"truncated caliper length {pieces(x)[2]:.6f} x width  (Zalgaller {ZETA:.6f})")
    out["thin_p"] = truncated_polyline(x) * h
    return out


if __name__ == "__main__":
    res = {"circle": [[-0.5, 0.0], [0.5, 0.0]]}                   # diameter of the unit-diameter circle, centred
    for key, P in paths().items():
        s, Q = place(np.asarray(P, float), SHAPES[key])
        print(f"{key:7s} best fit scale {s:.5f}")
        res[key] = np.round(Q, 5).tolist()
    out = Path(__file__).with_name("overview_paths.json")
    out.write_text(json.dumps(res))
    print("wrote", out)
