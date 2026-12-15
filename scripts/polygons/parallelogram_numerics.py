"""Do the parallelograms left uncovered (§17) have E = zeta?  Multistart polyline optimisation (noise ~3e-4) for a few
of them, compared with zeta and with Zalgaller's curve itself (which escapes every parallelogram of width 1)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, time, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from lif.escape import polygon, solve
from lif.zalgaller import ZETA


def job(args):
    th_d, L = args
    th = np.radians(th_d); k = 1 / np.tan(th)
    F = polygon([(0, 0), (L, 0), (L + k, 1), (k, 1)])
    res = solve(F, n_vertices=(4, 6, 8, 12), starts=8, seed=1, keep=3, rounds=3)
    return th_d, L, L * np.sin(th), res[0][0]


if __name__ == "__main__":
    cases = [(60, 2.0), (80, 1.6), (40, 2.4), (70, 1.2), (50, 2.8)]
    t0 = time.time()
    with Pool(3) as p:
        for th_d, L, h2, best in p.imap(job, cases):
            print(f"theta {th_d} L {L} h2 {h2:.3f}: best polyline escape length {best:.5f}  (zeta {ZETA:.5f}; "
                  f"difference {best - ZETA:+.4f})", flush=True)
    print(f"{time.time() - t0:.0f} s")
