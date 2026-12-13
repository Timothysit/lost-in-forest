"""Undecided trapezoids (trapezoid_map.log): which circuits are tight for Zalgaller's curve at the atom orientation (proof §11)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from lif.freeness import F_all, width_side, classify, free_arc_normals
lines = open("results/logs/trapezoid_map.log").read().splitlines()
und = [tuple(map(float, l.split()[:3])) + (l.split()[3] == "True",) for l in lines if l.startswith("   ")]
stats = {}
for b, l, x1, arc_ok in und:
    x2 = x1 + l
    V = [(0, 0), (b, 0), (x2, 1), (x1, 1)] if l > 0 else [(0, 0), (b, 0), (x1, 1)]
    nb, _ = width_side(V)
    res = []
    for mir in (False, True):
        # atom direction in Z frame is -90 deg; orientations putting it on bottom / top width line
        f_bot = F_all(V, np.array([nb + np.pi/2]), mir).max()
        f_top = F_all(V, np.array([nb + np.pi + np.pi/2]), mir).max()
        res.append((round(f_bot, 4), round(f_top, 4)))
    key = ("corner-type" if arc_ok else "other", any(min(r) > 1e-9 for r in res))
    stats.setdefault(key, []).append((b, l, x1, res))
for k, v in stats.items():
    print(k, len(v)); [print("    ", r) for r in v[:4]]
print("--- per-circuit values at the atom (AB on the bottom width line)")
from lif.freeness import circuits
neg = {True: 0, False: 0}; examples = []
for b, l, x1, arc_ok in und:
    x2 = x1 + l
    V = [(0, 0), (b, 0), (x2, 1), (x1, 1)] if l > 0 else [(0, 0), (b, 0), (x1, 1)]
    if l == 0: continue
    nb, _ = width_side(V)
    vals = [F_all(V, np.array([nb + np.pi/2]), m)[:, 0] for m in (False, True)]
    cs = circuits(V)
    tri = [k for k, c in enumerate(cs) if len(c[0]) == 3]
    worst = max(v[k] for v in vals for k in tri)
    neg[worst < -1e-6] += 1
    if len(examples) < 6 and arc_ok: examples.append((b, l, x1, [round(v[k], 4) for v in vals for k in tri]))
print("trapezoid undecided cells with all triangle circuits strictly slack-negative at atom:", neg[True], "  not:", neg[False])
print(examples)
