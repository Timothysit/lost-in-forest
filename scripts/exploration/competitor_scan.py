"""Collect many locally optimal escape paths (different topologies) for triangles inside the conjectured region
and run the calibration ledger on each. Question: which competitors are NOT certified (max|R| > 1), and how
short can they be? That is what the rigidity step has to handle."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, os, json
import numpy as np
from multiprocessing import Pool
from lif.escape import triangle, min_width, optimise, anneal, escape_length
from lif.calibration import best_marking
from ledger_scan import normalise
from lif.zalgaller import ZETA

TRIS = [(10, 20), (20, 30), (25, 29), (5, 32), (15, 15)]
NV = (3, 4, 5, 6, 8, 10, 14)
STARTS = 14


def job(c):
    a, b, nv, s = c
    F = triangle(a, b)
    rng = np.random.default_rng(1000 * nv + s)
    try:
        P, _ = optimise(rng.normal(size=(nv, 2)), F, M=720, iters=60)
        P = anneal(P, F, M=1440, taus=(1e-2, 3e-3, 1e-3, 0.0), iters=40)
    except Exception:
        return None
    Pn = normalise(P, a, b)
    L = float(np.linalg.norm(np.diff(Pn, axis=0), axis=1).sum())
    m, S, rot, mir = best_marking(Pn, a, b, n_arc=120)
    np.save(f"results/competitors/c_{a}_{b}_{nv}_{s}.npy", Pn)
    return dict(a=a, b=b, nv=nv, seed=s, len_over_zeta=L / ZETA, maxR=float(m), S_over_zeta=float(S / ZETA),
                nverts=len(Pn))


if __name__ == "__main__":
    os.makedirs("results/competitors", exist_ok=True)
    cases = [(a, b, nv, s) for a, b in TRIS for nv in NV for s in range(STARTS)]
    with Pool(16) as pool:
        rows = [r for r in pool.imap_unordered(job, cases) if r]
    json.dump(rows, open("results/competitors.json", "w"), indent=1)
    for a, b in TRIS:
        R = sorted([r for r in rows if (r["a"], r["b"]) == (a, b)], key=lambda r: r["len_over_zeta"])
        bad = [r for r in R if r["maxR"] > 1 + 1e-4]
        print(f"T({a},{b}): {len(R)} paths; shortest {R[0]['len_over_zeta']:.5f} (max|R| {R[0]['maxR']:.4f}); "
              f"uncertified {len(bad)}, shortest uncertified len/zeta = "
              f"{bad[0]['len_over_zeta'] if bad else float('nan'):.5f}")
        for r in R[:12]:
            print(f"    len/zeta {r['len_over_zeta']:.5f}  max|R| {r['maxR']:.4f}  S/zeta {r['S_over_zeta']:.4f}  nv {r['nv']}")
