"""Locate the arc-mechanism onset in beta using the exact Zalgaller curve as seed.
gain(b) = 1 - L_tri / (w * L_strip), both from the same seed and the same local optimiser.
If the onset is 2*phi, gain^(1/3) should be linear in b and vanish at 33.2369 deg."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, os, json
import numpy as np
from multiprocessing import Pool
from lif.escape import strip, triangle, min_width, anneal, escape_length
from lif.zalgaller import curve, THETA_ARC

P0 = curve(40)
P0 = P0 - P0[0]


def run(case):
    if case == "strip":
        F, w = strip(1.0), 1.0
    else:
        F = triangle(*case); w = min_width(F)
    P = anneal(P0 * w, F, M=2430, taus=(1e-3, 3e-4, 1e-4, 0.0), iters=80)
    return case, escape_length(P, F) / w


if __name__ == "__main__":
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
    bs = [32.0, 33.0, 34.0, 34.5, 35.0, 35.5, 36.0, 37.0, 38.0]
    with Pool(len(bs) + 1) as pool:
        out = dict(pool.map(run, ["strip"] + [(a, b) for b in bs]))
    Ls = out.pop("strip")
    rows = [dict(a=a, b=k[1], gain=1 - v / Ls) for k, v in out.items()]
    print(f"strip seed-optimised: {Ls:.9f}   2phi = {np.degrees(THETA_ARC):.4f}")
    for r in rows:
        print(f"b={r['b']:5.2f}  gain={r['gain']: .3e}  cbrt={np.cbrt(max(r['gain'],0)):.5f}")
    g = np.array([[r['b'], r['gain']] for r in rows if r['gain'] > 3e-7])
    s, c = np.polyfit(g[:, 0], np.cbrt(g[:, 1]), 1)
    print(f"cube-root linear fit onset b0 = {-c/s:.3f} deg")
    json.dump(dict(strip=Ls, rows=rows), open(f"results/onset_a{a:g}.json", "w"), indent=1)
