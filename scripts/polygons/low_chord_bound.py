"""Lower bound for convex escape paths that are LOW over their chord (height < 1), symmetric trapezoid K.

Frame: chord F = (0,0) -> T = (c,0) on the x-axis, path above it (y >= 0), height h(90 deg) < 1.
For a direction t (in the path's frame), escape at the two rotations that put t on a width line needs
    S(t):  h(t) + h(t+pi) >= 1                                  (width >= 1; covers both rotations), or
    T1(t) and T1(t+pi), with T1(s): h(s) + p h(s+pi+g) + q h(s+pi-g) >= H1   (leg triangle, height H1).
At t = -90 (the chord normal) S fails because the path is low, so T1(-90) and T1(90) are forced.
Relaxation: one support point per direction used, in convex position, visited in angular order; the length is at
least the polygon F -> points -> T. For a fixed choice (S or T1) at each sampled direction this is a convex program
(SOCP). Branch and bound over the choices gives a lower bound valid for every low convex escape path.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import itertools, time
import numpy as np
import cvxpy as cp
from lif.zalgaller import ZETA

D2R = np.pi / 180


def setup(b, l):
    g = np.arctan(1 / ((b - l) / 2)); H1 = (b / 2) * np.tan(g); p = q = 1 / (2 * np.cos(g))
    return g, H1, p, q


def solve_branch(base_dirs, choice, g, H1, p, q, extra_dirs=(), h_max=1.0, solver="CLARABEL"):
    """Minimise the polygon length for one assignment choice[t] in {'S', 'T'} (forced 'T' at -90)."""
    need = set()
    def add(a): need.add(round(float(np.mod(a, 360)), 9))
    for t in list(base_dirs) + [-90.0]:
        for s in (t, t + 180):
            add(s); add(s + 180 + np.degrees(g)); add(s + 180 - np.degrees(g))
    for a in extra_dirs: add(a)
    add(90.0)
    dirs = sorted(need, key=lambda a: np.mod(-90 - a, 360))       # clockwise from the chord normal
    idx = {a: k for k, a in enumerate(dirs)}
    n = len(dirs)
    P = cp.Variable((n, 2)); c = cp.Variable(nonneg=True)
    U = np.array([[np.cos(a * D2R), np.sin(a * D2R)] for a in dirs])
    F = np.zeros(2)
    T = cp.hstack([c, 0])
    cons = [P[:, 1] >= 0]
    hv = cp.sum(cp.multiply(P, U), axis=1)                          # h(dir_k) = P_k . u_k
    for k in range(n):                                               # P_k supports direction k among all points
        cons += [hv[k] >= P[j] @ U[k] for j in range(n) if j != k]
        cons += [hv[k] >= 0, hv[k] >= c * U[k, 0]]                  # F and T
    cons += [hv[idx[90.0]] <= h_max]                                 # low over the chord
    h = lambda a: hv[idx[round(float(np.mod(a, 360)), 9)]]
    def T1(s): return h(s) + p * h(s + 180 + np.degrees(g)) + q * h(s + 180 - np.degrees(g)) >= H1
    cons += [T1(-90.0), T1(90.0)]
    for t, ch in choice.items():
        cons += [h(t) + h(t + 180) >= 1] if ch == "S" else [T1(t), T1(t + 180)]
    pts = [F] + [P[k] for k in range(n)] + [T]
    L = sum(cp.norm(pts[k + 1] - pts[k]) for k in range(len(pts) - 1))
    prob = cp.Problem(cp.Minimize(L), cons)
    try:
        prob.solve(solver=solver)
    except cp.SolverError:
        return np.inf
    return prob.value if prob.status in ("optimal", "optimal_inaccurate") else np.inf


def branch_and_bound(base_dirs, b, l, target=ZETA, verbose=True):
    g, H1, p, q = setup(b, l)
    best_lb = np.inf; nodes = 0
    stack = [{}]
    while stack:
        choice = stack.pop()
        val = solve_branch([t for t in base_dirs if t in choice], choice, g, H1, p, q,
                           extra_dirs=[t for t in base_dirs if t not in choice])
        nodes += 1
        if val >= target:
            continue                                                 # pruned: this branch already exceeds target
        free = [t for t in base_dirs if t not in choice]
        if not free:
            best_lb = min(best_lb, val)                              # a leaf below target: bound fails here
            continue
        t = free[0]
        stack += [{**choice, t: "S"}, {**choice, t: "T"}]
    return best_lb, nodes


if __name__ == "__main__":
    b, l = 3.5, 0.3
    g, H1, p, q = setup(b, l)
    print(f"trapezoid b={b} l={l}: leg angle {np.degrees(g):.3f}, H1={H1:.4f}; target zeta={ZETA:.5f}")
    base0 = solve_branch([], {}, g, H1, p, q)
    print(f"only the forced chord constraints: length >= {base0:.5f}")
    for base_dirs in ([20.0, 160.0], [17.0, 28.0, 152.0, 163.0], [17.0, 24.0, 31.0, 149.0, 156.0, 163.0]):
        t0 = time.time()
        lb, nodes = branch_and_bound(base_dirs, b, l)
        msg = "all branches exceed zeta" if lb == np.inf else f"weakest leaf {lb:.5f}"
        print(f"directions {base_dirs}: {msg}  ({nodes} nodes, {time.time() - t0:.0f}s)", flush=True)
