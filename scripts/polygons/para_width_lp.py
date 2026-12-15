"""Idea 1, approach (1) (§17): lower bound for class-(b) escape paths of a parallelogram K via the hull's width function.
Fit in K at rotation rho <=> w(90+rho) < 1 and w(90+theta+rho) < h2 (K = S ∩ S2), so escape is a condition on w alone.
Length of an open curve >= per(C) - diam(C) (C = hull; close the curve with its end chord). For a window U = (a, b) of
rotations where w < 1 (and w >= 1 off U, w >= h2 on U + theta), minimise per - w(d) over discretised support functions
(LP; d scanned). Prototype, floating point."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, cvxpy as cp
from lif.zalgaller import ZETA

N = 360                                   # directions 0..2pi, step 1 deg
ANG = np.arange(N) * 2 * np.pi / N; DT = 2 * np.pi / N


def lp(theta_d, h2, a_d, b_d, dlist, extra=()):
    """U = (a_d, b_d) plus the intervals in `extra` (list of (a, b), degrees of rotation)."""
    h = cp.Variable(N)
    edge = [(cp.hstack([h[-1], h[:-1]]) + cp.hstack([h[1:], h[0]]) - 2 * np.cos(DT) * h) / np.sin(DT)][0]
    per = cp.sum(edge)
    w = h[: N // 2] + h[N // 2:]                                    # width at directions j deg, j = 0..179
    idx = lambda deg: int(round(deg)) % 180
    inU = np.zeros(180, bool)
    for lo_, hi_ in [(a_d, b_d)] + list(extra):
        for r in range(int(np.floor(lo_)), int(np.ceil(hi_)) + 1):
            if lo_ < r < hi_: inU[idx(90 + r)] = True
    cons = [edge >= 0]
    for j in range(180):
        if inU[j]:
            cons += [w[j] <= 1, w[idx(j + theta_d)] >= h2]
        else:
            cons += [w[j] >= 1]
    best = np.inf
    for d in dlist:
        pr = cp.Problem(cp.Minimize(per - w[idx(d)]), cons)
        pr.solve(solver=cp.CLARABEL)
        if pr.status == "optimal": best = min(best, pr.value)
        elif pr.status.startswith("infeasible"): return np.inf
    return best


if __name__ == "__main__":
    th, L = 60, 2.0
    h2 = L * np.sin(np.radians(th))
    print(f"K({th}, {L}): h2 {h2:.4f}, zeta {ZETA:.4f}, long diagonal {np.hypot(L + 1/np.tan(np.radians(th)), 1):.4f}")
    dl = range(0, 180, 6)
    for a, b in [(-0.5, 0.5), (-2.5, 2.5), (-5.5, 5.5), (-10.5, 10.5), (-20.5, 20.5), (-0.5, 10.5), (-10.5, 0.5), (-30.5, 30.5)]:
        print(f"  U = ({a}, {b}) deg: lower bound per - diam >= {lp(th, h2, a, b, dl):.4f}", flush=True)
