"""Five-point (outer-order) exclusion for Conjecture P: rerun certify_fivepoint.py's exact certificate on the region
    S_P = {a, b <= 2 phi,  2 psi <= a + b <= 59.25 deg}  (contains R_P = {s >= 2 psi, max(a, b) <= 2 t1(s)}, since
    t1(s) <= phi for s >= 2 psi and 4 t1(s) >= s forces s <= 2 g* = 59.2492 deg).
The claim certified is the same as for Theorem A (every exceptional 4-chord chain is longer than zeta, with
h <= zeta/(1 + sqrt 2)); since L(s) <= zeta, it excludes outer orders for any path shorter than L(s).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time, json
from fractions import Fraction as Fr
import certify_fivepoint as M

S_TOP = Fr("59.25")
PSI2_LOW = M.TWO_PSI_DEG_UP - Fr(1, 10**6)          # 2 psi = 55.1107..., rounded down for the "below" test
M.TWO_PSI_DEG_UP = S_TOP                             # the original skips cells with a0 + b0 > this
_orig = M.certify_cell


def certify_cell(a0, a1, b0, b1, depth=0, maxdepth=6, log=None):
    if a1 + b1 < PSI2_LOW:                           # entirely below 2 psi: covered by Theorem A, not needed
        return []
    return _orig(a0, a1, b0, b1, depth, maxdepth, log)
M.certify_cell = certify_cell


if __name__ == "__main__":
    from multiprocessing import Pool
    import numpy as np
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    top = float(M.TWO_PHI_DEG_UP)
    edges = [0.0] + list(np.arange(1.25, top, step)) + [top]
    edges = [float(Fr(str(round(e, 6)))) for e in edges[:-1]] + [top + 1e-9]
    cells = [(edges[i], edges[i + 1], edges[j], edges[j + 1])
             for i in range(len(edges) - 1) for j in range(len(edges) - 1)
             if edges[i + 1] + edges[j + 1] >= float(PSI2_LOW) and edges[i] + edges[j] <= float(S_TOP)]
    t0 = time.time()
    with Pool(4) as p:
        res = [r for rs in p.map(M.job, cells) for r in rs]
    worst = min(res, key=lambda r: r[1])
    print(f"{len(cells)} initial cells -> certified {len(res)} cells in {time.time() - t0:.0f}s; worst certified "
          f"lower bound {float(worst[1]):.6f} > zeta_up {float(M.ZETA_UP):.6f} on cell {worst[0]}")
    json.dump([dict(cell=c, bound=float(v)) for c, v in res], open("results/phase2_fivepoint_certificate.json", "w"),
              indent=1)
