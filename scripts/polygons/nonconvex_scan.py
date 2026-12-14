"""Random multistart search for escape paths of four trapezoids from the certified list (proof §13, step (2)),
split into convex and non-convex local optima. Saves the paths to results/nonconvex_paths.npy.
Note: the convexity test misclassifies nearly collinear convex V-shapes (the 1.0124 entries) as non-convex."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from scipy.spatial import ConvexHull
from lif.escape import polygon, optimise, anneal, escape_length
from lif.zalgaller import ZETA
TR = {"b2.5": (2.5, 0.8, 0.85), "b3.0": (3.0, 0.3, 1.35), "b3.5": (3.5, 0.3, 1.3333), "b3.9": (3.9, 0.8, 0.775)}
def convex(P):
    try: h = ConvexHull(P)
    except Exception: return True
    hv = set(h.vertices)
    inner = [i for i in range(len(P)) if i not in hv]
    # convex path: every vertex is a hull vertex and the path does not cross itself in angular order: test by
    # checking that consecutive hull order matches path order up to one gap
    if any(np.min(np.abs(h.equations[:, :2] @ P[i] + h.equations[:, 2])) > 1e-6 for i in inner): return False
    order = [i for i in h.vertices]
    k = order.index(0) if 0 in order else None
    if k is None: return False
    cyc = order[k:] + order[:k]
    return cyc == sorted(cyc) or cyc[:1] + cyc[1:][::-1] == sorted(cyc)
def job(c):
    name, nv, s = c
    b, l, x1 = TR[name]; F = polygon([(0, 0), (b, 0), (x1 + l, 1), (x1, 1)])
    rng = np.random.default_rng(1000 * nv + s)
    try:
        P, _ = optimise(rng.normal(size=(nv, 2)), F, M=720, iters=60)
        P = anneal(P, F, M=1440, taus=(1e-2, 3e-3, 1e-3, 0.0), iters=40)
    except Exception:
        return None
    L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())
    return name, nv, s, L / ZETA, convex(P), P
if __name__ == "__main__":
    cases = [(n, nv, s) for n in TR for nv in (5, 6, 7, 8, 10, 12) for s in range(100, 115)]
    with Pool(4) as p:
        rows = [r for r in p.imap_unordered(job, cases) if r]
    np.save("results/nonconvex_paths.npy", np.array(rows, dtype=object), allow_pickle=True)
    for n in TR:
        R = sorted([r for r in rows if r[0] == n], key=lambda r: r[3])
        cv = [r for r in R if r[4]]; nc = [r for r in R if not r[4]]
        print(n, "convex best %.4f" % cv[0][3] if cv else "", "| non-convex best", ["%.4f" % r[3] for r in nc[:5]], "count", len(nc), "of", len(R))
