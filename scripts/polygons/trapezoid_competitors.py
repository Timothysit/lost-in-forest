"""Certified truncated-caliper competitors for symmetric trapezoids (proof §12).
Trapezoid: base [0, b], top of length l centred, height 1. At the atom orientation the curve escapes the triangle T1
formed by the base and the legs (leg angle g1, height H1), so the family from_ae(a, e, g1, H1) is used."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from lif.truncated import best_ae, certify, trapezoid_V, triangle_V, ZETA
from lif.freeness import width_side

def job(args):
    b, l = args
    V = trapezoid_V(b, l) if l > 0 else triangle_V(np.arctan(2 / b))
    if abs(width_side(V)[1] - 1) > 1e-9:
        return b, l, None
    g1 = np.arctan(1 / ((b - l) / 2)); H1 = (b / 2) * np.tan(g1)
    x, ae = best_ae(V, g1, H1, e0=0.05)
    ok, L, sg, m, err = certify(x, V)
    return b, l, (ok, L, 1 - L / ZETA, g1, H1, ae)

if __name__ == "__main__":
    jobs = [(b, l) for b in (3.6, 3.5, 3.4, 3.3, 3.1) for l in (0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5)]
    with Pool(4) as p:
        for b, l, r in p.imap(job, jobs):
            if r is None:
                print(f"b={b} l={l}: min width not on the base, skipped"); continue
            ok, L, gain, g1, H1, ae = r
            verdict = "E < zeta (certified)" if ok and gain > 0 else "no certified gain"
            print(f"b={b:.2f} l={l:.2f}: leg angle {np.degrees(g1):.3f} H1={H1:.4f}  best length {L:.7f} "
                  f"gain {gain:+.2e}  {verdict}", flush=True)
