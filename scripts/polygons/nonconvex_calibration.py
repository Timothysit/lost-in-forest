"""Disjunctive calibration (strip measure, atom on each hull-gap normal) for a given escape path: per source the
option (strip, or T1 at either base orientation) may be mixed; the mixture minimising the ledger maximum is found by
SOCP. Proof §13, step (2): the shortest non-convex path for b = 2.5, l = 0.8 is not certified (min max|R| > 1)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np, cvxpy as cp, warnings; warnings.filterwarnings("ignore")
from scipy.spatial import ConvexHull
from scipy.spatial import ConvexHull
from lif.zalgaller import phi, psi, ZETA
from lif.calibration import MU
TOL = 2e-3
u = lambda d: np.stack([np.cos(d), np.sin(d)], -1)

def sources(n=200):
    e = np.linspace(phi, np.pi/2 - 2*psi, n+1); t1 = (e[1:]+e[:-1])/2
    e = np.linspace(np.pi/2 + 2*psi, np.pi - phi, n+1); t2 = (e[1:]+e[:-1])/2
    w = (np.pi/2 - 2*psi - phi)/n
    return np.r_[t1, t2], np.full(2*n, w)

from lif.zalgaller import ZETA

def contrib(P, vecs, natom):
    """state contributions (n_states, 2) of a vector list, late-tie assignment, atom pieces split F/T."""
    proj = vecs @ P.T; h = proj.max(1); tol = 1e-6 * max(1, np.abs(proj).max())
    add = np.zeros((len(P), 2))
    for j, (r, m) in enumerate(zip(proj, h)):
        sup = np.flatnonzero(r >= m - tol)
        if j < natom: add[sup[0]] += vecs[j]/2; add[sup[-1]] += vecs[j]/2
        else: add[sup[-1]] += vecs[j]
    return np.cumsum(add[::-1], 0)[::-1][1:]

def best(P, b, l, x1, n=60):
    a1, b1 = np.arctan2(1, x1), np.arctan2(1, b - x1 - l)
    H1 = b/(1/np.tan(a1)+1/np.tan(b1)); p1, q1 = np.sin(b1)/np.sin(a1+b1), np.sin(a1)/np.sin(a1+b1)
    hull = ConvexHull(P); V = P[hull.vertices]; t0, m0 = sources(n)
    hP = lambda d: (u(d) @ P.T).max(-1)
    res = []
    for i in range(len(V)):
        A, B = V[i], V[(i+1) % len(V)]
        nrm = np.array([B[1]-A[1], A[0]-B[0]]); nrm /= np.linalg.norm(nrm)
        rot = np.arctan2(nrm[1], nrm[0]) + np.pi/2
        for mir in (False, True):
            t = (np.pi - t0 if mir else t0) + rot; ta = rot - np.pi/2
            for aa, bb in ((a1, b1), (b1, a1)):
                def opts(tt, m, atom):
                    o = []
                    if hP(tt)+hP(tt+np.pi) >= 1-TOL: o.append([(tt, m), (tt+np.pi, m)])
                    for base in (tt, tt+np.pi):
                        dirs = [base, base+np.pi+aa, base+np.pi-bb]; ws = [1, p1, q1]
                        if sum(w*hP(d) for d, w in zip(dirs, ws)) >= H1-TOL: o.append([(d, m*w/H1) for d, w in zip(dirs, ws)])
                    return o
                allo = [opts(ta, MU, True)] + [opts(tt, m, False) for tt, m in zip(t, m0)]
                if any(not o for o in allo): continue
                C = []
                for k, o in enumerate(allo):
                    cs = []
                    for v in o:
                        vecs = np.array([m*u(np.array(d)) for d, m in v])
                        cs.append(contrib(P, vecs, natom=1 if (k == 0 and v[0][0] == ta) else 0))
                    C.append(np.array(cs))
                lam = [cp.Variable(len(c), nonneg=True) for c in C]
                R = sum(cp.hstack([lam[k] @ C[k][:, j, 0] for j in range(C[0].shape[1])]) for k in range(len(C))), \
                    sum(cp.hstack([lam[k] @ C[k][:, j, 1] for j in range(C[0].shape[1])]) for k in range(len(C)))
                z = cp.Variable()
                cons = [cp.sum(l) == 1 for l in lam] + [cp.norm(cp.hstack([R[0][j], R[1][j]])) <= z for j in range(C[0].shape[1])]
                pr = cp.Problem(cp.Minimize(z), cons); pr.solve(solver=cp.CLARABEL)
                res.append((z.value, i, mir))
    return min(res) if res else (float('inf'), -1, None)

if __name__ == "__main__":
    TR = {"b2.5": (2.5, 0.8, 0.85), "b3.0": (3.0, 0.3, 1.35), "b3.5": (3.5, 0.3, 1.3333), "b3.9": (3.9, 0.8, 0.775)}
    rows = np.load("results/nonconvex_paths.npy", allow_pickle=True)
    for nm, tr in TR.items():
        R = sorted([r for r in rows if r[0] == nm and not r[4] and r[3] > 1.02], key=lambda r: r[3])
        seen = []
        for r in R:
            if any(abs(r[3]-s) < 3e-3 for s in seen): continue
            seen.append(r[3])
            print(nm, "non-convex len/zeta %.4f" % r[3], "optimal mixed choice: min max|R| = %.4f (gap %d, mirror %s)" % best(r[5], *tr), flush=True)
            if len(seen) >= 2: break
