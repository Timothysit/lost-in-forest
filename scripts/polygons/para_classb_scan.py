"""Idea 1 (§17): classify all local optima of the general escape-path solver for a parallelogram K by their minimum width.
min width < 1 (fits the strip S at some rotation) = class (b); E(K) = zeta iff every class-(b) escape path has length
>= zeta. Reports the shortest class-(b) local optimum found for each K."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, warnings, time; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from lif.escape import polygon, multistart, refine, escape_length, margin_ratio
from lif.zalgaller import ZETA


def min_width(P, M=7200):
    t = np.linspace(0, np.pi, M, endpoint=False); U = np.c_[np.cos(t), np.sin(t)]; pr = U @ P.T
    return (pr.max(1) - pr.min(1)).min()


def job(args):
    th_d, L, seed = args
    th = np.radians(th_d); k = 1 / np.tan(th); F = polygon([(0, 0), (L, 0), (L + k, 1), (k, 1)])
    res = multistart(F, n_vertices=(4, 6, 8, 12), starts=6, seed=seed)
    out = []
    for Lc, P in res[:8]:
        Pr = refine(P, F, rounds=2)
        r, _ = margin_ratio(Pr, F, 40000); Pr = Pr / r
        out.append((escape_length(Pr, F), min_width(Pr)))
    return th_d, L, out


if __name__ == "__main__":
    cases = [(70, 1.2), (80, 1.6), (60, 2.0), (40, 2.4), (50, 2.8)]
    jobs = [(c[0], c[1], s) for c in cases for s in range(3)]
    t0 = time.time()
    with Pool(3) as p:
        res = p.map(job, jobs)
    for th_d, L in cases:
        allo = sorted(o for r in res if r[0] == th_d and r[1] == L for o in r[2])
        b = [o for o in allo if o[1] < 1 - 1e-3]
        h2 = L * np.sin(np.radians(th_d))
        print(f"theta {th_d} L {L} h2 {h2:.3f}: best overall {allo[0][0]:.4f} (min width {allo[0][1]:.4f}); "
              f"best class-(b) {b[0][0] if b else float('nan'):.4f} (min width {b[0][1] if b else float('nan'):.4f}); "
              f"{len(b)} of {len(allo)} local optima are class (b)   [zeta {ZETA:.4f}]", flush=True)
    print(f"{time.time() - t0:.0f} s")
