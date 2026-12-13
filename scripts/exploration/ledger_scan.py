"""Ledger diagnostic on saved optimal paths: with the strip calibration (calibration.py), find the atom-on-edge
marking minimising max|R|. A path shorter than zeta*w must have max|R| > 1 for every marking."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, os, glob, re, json
import numpy as np
from multiprocessing import Pool
from lif.calibration import best_marking
from lif.escape import triangle, min_width
from lif.zalgaller import ZETA, THETA_ARC, THETA_CORNER


def constraint_min(P, a, b, M=200000):
    a, b = np.radians(a), np.radians(b); p, q = np.sin(b)/np.sin(a+b), np.sin(a)/np.sin(a+b)
    t = np.linspace(0, 2*np.pi, M, endpoint=False)
    h = lambda th: (np.c_[np.cos(th), np.sin(th)] @ P.T).max(1)
    return (h(t) + p*h(t+np.pi+a) + q*h(t+np.pi-b)).min()


def normalise(P, a, b):
    """Scale to width-1 triangle in calibration.py's convention, exactly at the escape threshold."""
    P = P / min_width(triangle(a, b))
    if constraint_min(P, a, b, 20000) < 0.99:
        P = P * np.array([-1, 1])
    return P / constraint_min(P, a, b)


def job(f):
    a, b = map(float, re.findall(r"path_([\d.]+)_([\d.]+)", f)[0])
    P = normalise(np.load(f), a, b)
    m, S, rot, mir = best_marking(P, a, b)
    inside = bool(a + b <= np.degrees(THETA_CORNER) and max(a, b) <= np.degrees(THETA_ARC))
    return dict(a=a, b=b, inside=inside, len_over_zeta=float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / ZETA),
                maxR=float(m), S_over_zeta=float(S / ZETA))


if __name__ == "__main__":
    files = sorted(glob.glob("results/path_*.npy"))
    with Pool(16) as pool:
        rows = pool.map(job, files)
    rows.sort(key=lambda r: (r["a"], r["b"]))
    for r in rows:
        print(f"({r['a']:4.0f},{r['b']:4.0f}) inside={r['inside']!s:5} len/zeta={r['len_over_zeta']:.5f} "
              f"max|R|={r['maxR']:.5f} S/zeta={r['S_over_zeta']:.5f}")
    json.dump(rows, open("results/ledger_saved_paths.json", "w"), indent=1)
