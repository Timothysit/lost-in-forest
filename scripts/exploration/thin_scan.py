"""Direction A: is E(T) = zeta * minwidth(T) for thin triangles?

For each triangle (base angles a <= b on the longest side, unit base):
  * seed   : the numerically optimal strip path, scaled to the triangle's minimum width w,
             then re-optimised for the triangle (so it can only get shorter if Zalgaller is beaten
             locally);
  * free   : multistart from random polylines + refinement (global-ish search);
Report ratio = best / (w * L_strip), where L_strip is the strip optimum computed with the
same discretisation (so polyline error largely cancels). ratio < 1 means the scaled Zalgaller
curve is beaten.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, json, time, os
import numpy as np
from multiprocessing import Pool
from lif.escape import *

OUT = "results"
os.makedirs(OUT, exist_ok=True)


def strip_reference():
    path = f"{OUT}/strip_path.npy"
    if os.path.exists(path):
        P = np.load(path)
    else:
        res = solve(strip(1.0), seed=0)
        P = res[0][1]
        np.save(path, P)
    return P, escape_length(P, strip(1.0))


def run_case(args):
    a, b, Ps, Ls = args
    F = triangle(a, b)
    w = min_width(F)
    t0 = time.time()
    seed_P = anneal(Ps * w, F, M=2430, taus=(1e-3, 3e-4, 1e-4, 0.0), iters=80)
    seed_L = escape_length(seed_P, F)
    free = solve(F, seed=int(a * 1000 + b))
    free_L, free_P = free[0]
    best_L, best_P = min((seed_L, seed_P), (free_L, free_P), key=lambda x: x[0])
    rec = dict(a=a, b=b, w=w, zeta_w=ZETA * w, strip_num=Ls * w,
               seed=seed_L, free=free_L, ratio=best_L / (Ls * w),
               free_ratio=free_L / (Ls * w), seed_ratio=seed_L / (Ls * w),
               secs=time.time() - t0)
    np.save(f"{OUT}/path_{a:g}_{b:g}.npy", best_P)
    return rec


if __name__ == "__main__":
    Ps, Ls = strip_reference()
    print(f"strip reference: {Ls:.6f} (exact {ZETA})", flush=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "iso"
    if mode == "iso":
        cases = [(x, x) for x in (15, 20, 24, 26, 27, 28, 29, 30, 32, 36, 40, 44)]
    elif mode == "fine":
        cases = [(a, b) for a in (3, 8, 15) for b in (32, 33, 34, 35, 36, 37, 38)]
        cases += [(10, 44), (10, 46), (20, 34), (20, 36), (25, 29), (25, 31), (18, 36), (18, 38)]
    else:  # scalene grid, a <= b, longest side = base  <=> apex angle >= b
        cases = [(a, b) for a in range(5, 45, 5) for b in range(a, 90, 5)
                 if 180 - a - b >= b]
    with Pool(min(16, len(cases))) as pool:
        recs = []
        for rec in pool.imap_unordered(run_case, [(a, b, Ps, Ls) for a, b in cases]):
            recs.append(rec)
            print(json.dumps({k: (round(v, 6) if isinstance(v, float) else v) for k, v in rec.items()}),
                  flush=True)
    recs.sort(key=lambda r: (r["a"], r["b"]))
    json.dump(recs, open(f"{OUT}/scan_{mode}.json", "w"), indent=1)
