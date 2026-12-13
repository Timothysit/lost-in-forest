"""Map of trapezoids (0,0),(b,0),(x2,1),(x1,1), min width 1: Corollary G (E = zeta) vs Proposition N (E < zeta)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from multiprocessing import Pool
from lif.freeness import classify, width_side, corollary_G, TWO_PHI, TWO_PSI

def cell(args):
    b, l, x1 = args
    x2 = x1 + l
    V = [(0, 0), (b, 0), (x2, 1), (x1, 1)] if l > 0 else [(0, 0), (b, 0), (x1, 1)]
    if abs(width_side(V)[1] - 1) > 1e-9:
        return None
    g, nz = classify(b, x1, x2)
    # "corner type": some apex has max(angles) <= 2 phi (arc condition met) but none meets the sum condition
    xs = [x for x in np.linspace(x1, x2, 201) if 0 < x < b]
    arc_ok = any(max(np.arctan(1/x), np.arctan(1/(b-x))) <= TWO_PHI for x in xs)
    return b, l, x1, g, nz, arc_ok

if __name__ == "__main__":
    jobs = [(b, l, x1) for b in (2.5, 3.0, 3.5, 3.9, 4.5, 5.5, 7.0) for l in (0.0, 0.3, 0.8, 1.5, 2.2)
            for x1 in np.round(np.linspace(0, b - l, 13), 4)]
    with Pool(4) as p:
        res = [r for r in p.map(cell, jobs) if r is not None]
    both = [r for r in res if r[3] and r[4]]
    undec = [r for r in res if not r[3] and not r[4]]
    print(f"{len(res)} trapezoids: G holds {sum(1 for r in res if r[3])}, N holds {sum(1 for r in res if r[4])}, "
          f"both (contradiction!) {len(both)}, undecided {len(undec)}")
    print("undecided cells (b, top length, x1, arc-condition met by some apex):")
    for r in undec:
        print("  ", r[0], r[1], r[2], r[5])
    if both:
        print("CONTRADICTIONS:", both)
