"""Idea 1 (§17), prototype: lower bound on the length of class-(b) escape paths of a parallelogram K (width 1) by a case
tree over a few test rotations. Class (b): rotated so that 0 <= y <= 1 (fits the strip S at rotation 0).
At rotation rho the path escapes K, so width(n + rho) >= 1 [option S] or width(m + rho) >= h2 [option S2]
(n = 90 deg, m = 90 deg + theta; at rho = 0 option S is impossible). Each option gives a witness pair (P, Q) with
(P - Q).u >= c. Length >= the chain through all witness points in their (unknown) curve order. Bound = min over options
and orders of the SOCP value. Floating point (prototype)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, cvxpy as cp, itertools, time
from lif.zalgaller import ZETA


def bound(th, L, rhos):
    h2 = L * np.sin(th); n, m = np.pi / 2, np.pi / 2 + th
    k = 2 * len(rhos)
    best = (np.inf, None)
    opts = [("S2",)] + [("S", "S2")] * (len(rhos) - 1)
    for choice in itertools.product(*opts):
        X = cp.Variable((k, 2)); cons = [X[:, 1] >= 0, X[:, 1] <= 1]
        for r, (rho, c) in enumerate(zip(rhos, choice)):
            d = (n if c == "S" else m) + rho; val = 1.0 if c == "S" else h2
            cons.append((X[2 * r] - X[2 * r + 1]) @ np.array([np.cos(d), np.sin(d)]) >= val)
        Pord = cp.Parameter((k, k))                     # permutation matrix
        Y = Pord @ X
        prob = cp.Problem(cp.Minimize(cp.sum(cp.norm(Y[1:] - Y[:-1], axis=1))), cons)
        for perm in itertools.permutations(range(k)):
            if perm[0] > perm[-1]: continue             # reversal symmetry
            Pm = np.zeros((k, k)); Pm[np.arange(k), perm] = 1; Pord.value = Pm
            prob.solve(solver=cp.CLARABEL)
            if prob.value < best[0]: best = (prob.value, (choice, perm))
    return best


if __name__ == "__main__":
    th, L = np.radians(60), 2.0
    diag = np.hypot(L + 1 / np.tan(th), 1)
    print(f"K(60, 2.0): zeta {ZETA:.4f}, long diagonal {diag:.4f}")
    t0 = time.time()
    for rhos in ([0.0], [0.0, np.radians(90)], [0.0, np.radians(60)], [0.0, np.radians(120)], [0.0, np.radians(30)]):
        b, w = bound(th, L, rhos)
        print(f"  rotations {[round(np.degrees(r)) for r in rhos]}: class-(b) length >= {b:.4f}  (worst case {w[0]})  {time.time()-t0:.0f}s", flush=True)
