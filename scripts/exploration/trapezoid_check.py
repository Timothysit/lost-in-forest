"""Superseded: see freeness.py / proof §11. trap_skew actually has E < zeta (Proposition N); the optimiser's
~1e-4 noise hides the 1.4e-5 gain."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from multiprocessing import Pool
from lif.escape import polygon, solve, min_width, ZETA
SHAPES = {
  "trap_ok":   [(0, 0), (5, 0), (3.0, 1), (1.5, 1)],    # contact segment [1.5,3] above the middle of [0,5]: triangle angles 21.8, 21.8
  "trap_skew": [(0, 0), (4, 0), (3.6, 1), (3.2, 1)],    # top contact near the right end: no admissible inscribed triangle
}
def job(name):
    F = polygon(np.array(SHAPES[name], float))
    w = min_width(F)
    res = solve(F, seed=1)
    return name, w, res[0][0], res[0][0] / (ZETA * w)
if __name__ == "__main__":
    with Pool(2) as p:
        for name, w, L, r in p.map(job, list(SHAPES)):
            print(f"{name}: min width {w:.4f}, best escape length {L:.5f}, ratio to zeta*w {r:.5f}")
