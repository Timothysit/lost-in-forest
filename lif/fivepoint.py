"""Analogue of Temerev-Doria Lemma A.8 (outer-order exclusion) for thin triangles, width w = 1.

Metric frame: gap FT on y = 0, path in 0 <= y <= h, h <= HMAX = zeta/(1+sqrt2) (two-gap estimate).
Triangle: base on y = 0 from (0,0) to (cT,0), left base angle a, right base angle b; kL = cot a, kR = cot b.
Left arm supports the path at B = (kL yB, yB); the right arm is crossed at D = (cT - kR yD, yD); M = (xM, h).
All path points satisfy x >= kL y.  For every temporal order of F,B,M,D,T with F < M < T in which B or D lies
outside the open interval (F,T), minimise the 4-chord chain length (jointly convex in all positions and h).
Lemma holds for (a,b) if every such minimum exceeds zeta. The right-arm-supporting case is the same with a<->b.
"""
import itertools
import numpy as np
import cvxpy as cp
from lif.zalgaller import ZETA

HMAX = ZETA / (1 + np.sqrt(2))


def exceptional_orders():
    out = []
    for perm in itertools.permutations("FBMDT"):
        s = "".join(perm)
        if not (s.index("F") < s.index("M") < s.index("T")):
            continue
        inside = lambda X: s.index("F") < s.index(X) < s.index("T")
        if not (inside("B") and inside("D")):
            out.append(s)
    return out


def min_chain(a_deg, b_deg, order, hmax=HMAX):
    a, b = np.radians(a_deg), np.radians(b_deg)
    kL, kR = 1/np.tan(a), 1/np.tan(b); cT = kL + kR
    xF, xT, yB, yD, xM, h = (cp.Variable() for _ in range(6))
    P = {"F": cp.hstack([xF, 0]), "T": cp.hstack([xT, 0]), "B": cp.hstack([kL*yB, yB]),
         "D": cp.hstack([cT - kR*yD, yD]), "M": cp.hstack([xM, h])}
    obj = sum(cp.norm(P[order[i+1]] - P[order[i]]) for i in range(4))
    cons = [xF <= xT, yB >= 0, yD >= 0, yB <= h, yD <= h, h <= hmax, h >= 0,
            xF >= 0, xT >= 0, xM >= kL*h]
    pr = cp.Problem(cp.Minimize(obj), cons)
    pr.solve(solver=cp.CLARABEL)
    return pr.value, dict(xF=xF.value, xT=xT.value, yB=yB.value, yD=yD.value, xM=xM.value, h=h.value)


def worst(a_deg, b_deg):
    res = []
    for o in exceptional_orders():
        for (x, y) in ((a_deg, b_deg), (b_deg, a_deg)):
            v, sol = min_chain(x, y, o)
            res.append((v, o, (x, y), sol))
    return min(res, key=lambda r: r[0])


if __name__ == "__main__":
    import sys, os
    from multiprocessing import Pool
    from lif.zalgaller import THETA_ARC, THETA_CORNER
    A2, S2 = np.degrees(THETA_ARC), np.degrees(THETA_CORNER)
    print(len(exceptional_orders()), "exceptional orders; HMAX =", HMAX)
    cases = [(a, b) for a in np.arange(0.5, 33.3, 1.0) for b in np.arange(a, 33.3, 1.0) if a + b <= S2]
    cases += [(A2, S2 - A2), (S2/2, S2/2), (A2, 0.01), (0.01, 0.01)]
    with Pool(16) as p:
        out = p.starmap(worst, cases)
    out = sorted(zip(cases, out), key=lambda r: r[1][0])
    for (ab, (v, o, xy, sol)) in out[:8]:
        print(f"T{ab}: min chain {v:.5f} (zeta {ZETA:.5f}, ratio {v/ZETA:.4f}) order {o} as {xy} "
              f"h={sol['h']:.3f} yB={sol['yB']:.3f} yD={sol['yD']:.3f}")
