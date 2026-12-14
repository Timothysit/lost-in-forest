"""Truncated caliper past the corner boundary (proof notes §14), step 1: the 2-parameter optimum, the 5-parameter
family and a free polyline optimisation started from it, for isosceles T(g, g) of height 1."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from lif.truncated import best_ae, pieces, triangle_V, optimise as opt5, escape_margin, from_ae
from lif.escape import polygon, anneal, refine, escape_length, length
from lif.zalgaller import ZETA

def polyline(x, n_arc=24):
    pts, arcs, _ = pieces(x)
    A, T1, T2, C1, C2, T2m, T1m, B = pts
    (cB, t1, t2), (cA, s1, s2) = arcs
    arcB = np.c_[np.cos(np.linspace(t1, t2, n_arc)), np.sin(np.linspace(t1, t2, n_arc))]
    arcA = cA + np.c_[np.cos(np.linspace(s1, s2, n_arc)), np.sin(np.linspace(s1, s2, n_arc))]
    return np.vstack([A, arcB, C1, C2, arcA[::-1][::-1] if False else arcA, B])

def job(gdeg):
    g = np.radians(gdeg); V = triangle_V(g)
    x2, ae = best_ae(V, g)
    r = np.linspace(0, 2 * np.pi, 200000, endpoint=False)
    L2 = pieces(x2)[2] / (1 + max(0, -escape_margin(x2, V, r).min()))
    x5 = opt5(V, x0=x2, n=2880, rounds=4)
    L5 = pieces(x5)[2] / (1 + max(0, -escape_margin(x5, V, r).min()))
    F = polygon(V)
    P = polyline(x2)
    # order the arc about A correctly: from T2m to T1m
    P = anneal(P, F, M=2880, taus=(1e-3, 3e-4, 0.0), iters=60)
    Lf = escape_length(P, F)
    return gdeg, L2, L5, Lf, ae, x5, P

if __name__ == "__main__":
    with Pool(4) as p:
        res = p.map(job, [28.5, 29.0, 29.5, 30.0, 30.5])
    print("g      2-param       5-param       free polyline (start: 2-param)   zeta =", ZETA)
    for g, L2, L5, Lf, ae, x5, P in res:
        print(f"{g:4.1f}  {L2:.7f}   {L5:.7f}   {Lf:.7f}    a,e = {ae[0]:.5f},{ae[1]:.5f}   x5 = {np.round(x5, 5)}")
    np.save("results/truncated_step1.npy", np.array(res, dtype=object), allow_pickle=True)
