"""Corner mechanism, properly: cut C (depth eps, cut-normal offset g), then locally re-optimise the whole curve;
compare with re-optimising the uncut curve under the same settings."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from multiprocessing import Pool
from lif.escape import triangle, min_width, escape_length, anneal, unit
from lif.zalgaller import curve, THETA_CORNER
P0 = curve(60, 10, circumscribed=True); P0 = P0 - P0[0]
ic = len(P0) // 2
C = P0[ic]; u1 = P0[ic-1] - C; u2 = P0[ic+1] - C
nb = -(u1/np.linalg.norm(u1) + u2/np.linalg.norm(u2)); nb /= np.linalg.norm(nb)
gb = np.arctan2(nb[1], nb[0])

def cut(eps, g):
    if eps == 0: return P0.copy()
    n = unit(gb + g)
    p1 = C + u1 * eps / -(n @ u1); p2 = C + u2 * eps / -(n @ u2)
    return np.vstack([P0[:ic], p1, p2, P0[ic+1:]])

def job(c):
    a, b, eps, g = c
    F = triangle(a, b); w = min_width(F)
    P = anneal(cut(eps, g) * w, F, M=2430, taus=(3e-4, 1e-4, 0.0), iters=80)
    return c, escape_length(P, F) / w

if __name__ == "__main__":
    S = np.degrees(THETA_CORNER)
    tris = [(S/2-.5,)*2, (S/2+.5,)*2, (S/2+1.5,)*2, (25, S-25+1.5), (25, S-25-.5)]
    cuts = [(0, 0)] + [(0.01, g) for g in (-0.25, 0.0, 0.25)] + [(0.03, 0.0)]
    with Pool(16) as pool:
        out = dict(pool.map(job, [(a, b, e, g) for a, b in tris for e, g in cuts]))
    for a, b in tris:
        base = out[(a, b, 0, 0)]
        best = min(out[(a, b, e, g)] for e, g in cuts[1:])
        print(f"a={a:.3f} b={b:.3f} sum-2psi={a+b-S:+.2f}  uncut {base:.8f}  best cut {best:.8f}  gain {1-best/base:+.2e}", flush=True)
