"""Rigorous route for parallelograms (§17): class-(b) escape paths have length >= zeta, by branch and bound over the set
U of rotations (on a grid) where the hull width across S is < 1.  Floating-point LPs (HiGHS) — exploration stage.

Grid of outer normals u_j, j = 0..N-1, spacing D (D divides theta).  Variables: support values h_j of the hull C.
Valid relaxation of a class-(b) escape path, after rotating so that rho = 0 is in U:
  edge_j = (h_{j-1} + h_{j+1} - 2 cos D h_j) / sin D >= 0;
  rho_r in U  ->  W(90 + r D) <= 1,  W(90 + r D + theta) >= h2;     rho_r not in U -> W(90 + r D) >= 1;
  length >= cos(D/2) * per(P) - max_k W_k / cos(D/2),  per(P) = 2 tan(D/2) sum h_j.
Bound(node) = min over d of LP(min cos(D/2) per(P) - W_d / cos(D/2)).  Prune if >= ZETA (+tol) or infeasible."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, time
from scipy.optimize import linprog
from lif.zalgaller import ZETA


class Problem:
    def __init__(self, theta_d, L, D_d):
        self.th, self.L, self.D = theta_d, L, D_d
        self.N = int(round(360 / D_d)); self.M = self.N // 2
        assert abs(theta_d / D_d - round(theta_d / D_d)) < 1e-12
        self.kth = int(round(theta_d / D_d)); self.k90 = int(round(90 / D_d)) % self.M
        self.h2 = L * np.sin(np.radians(theta_d))
        D = np.radians(D_d); self.c = np.cos(D / 2)
        N = self.N
        E = np.zeros((N, N))
        for j in range(N):
            E[j, (j - 1) % N] += 1 / np.sin(D); E[j, (j + 1) % N] += 1 / np.sin(D); E[j, j] -= 2 * np.cos(D) / np.sin(D)
        self.E = E
        self.Wrow = np.zeros((self.M, N))
        for k in range(self.M): self.Wrow[k, k] = 1; self.Wrow[k, k + self.M] = 1
        self.perP = 2 * np.tan(D / 2) * np.ones(N)
        # translation gauge: h_0 = 0 and h_{N/4} = 0
        self.Aeq = np.zeros((2, N)); self.Aeq[0, 0] = 1; self.Aeq[1, N // 4] = 1

    def wk(self, r):                      # width index for rotation index r
        return (self.k90 + r) % self.M

    def bound(self, state):
        """state: dict r -> True (in U) / False (not in U). Returns the LP lower bound (inf if infeasible)."""
        A, b = [-self.E], [np.zeros(self.N)]              # -edge <= 0
        for r, inU in state.items():
            k = self.wk(r)
            if inU:
                A.append(self.Wrow[k:k + 1]); b.append([1.0])                                     # W_k <= 1
                A.append(-self.Wrow[(k + self.kth) % self.M:(k + self.kth) % self.M + 1]); b.append([-self.h2])  # W >= h2
            else:
                A.append(-self.Wrow[k:k + 1]); b.append([-1.0])                                   # W_k >= 1
        A = np.vstack(A); b = np.concatenate(b)
        best = np.inf
        for d in range(self.M):
            cobj = self.c * self.perP - self.Wrow[d] / self.c
            res = linprog(cobj, A_ub=A, b_ub=b, A_eq=self.Aeq, b_eq=[0, 0], bounds=(None, None), method="highs")
            if res.status == 2: return np.inf
            if res.status == 0: best = min(best, res.fun)
        return best


def bnb(P, target=ZETA, order=None, maxnodes=200000, verbose=True):
    M = P.M
    order = order or sorted(range(1, M), key=lambda r: min(r, M - r))          # branch near rho = 0 first
    stack = [({0: True}, 0)]; nodes = 0; worst_leaf = np.inf; t0 = time.time()
    while stack:
        state, depth = stack.pop(); nodes += 1
        bnd = P.bound(state)
        if bnd >= target: continue
        if depth == len(order):
            worst_leaf = min(worst_leaf, bnd)
            if verbose: print("  UNPRUNED LEAF", bnd, sorted(r for r, v in state.items() if v))
            continue
        if nodes > maxnodes: return False, nodes, "node limit"
        r = order[depth]
        for v in (False, True):
            s2 = dict(state); s2[r] = v; stack.append((s2, depth + 1))
        if verbose and nodes % 200 == 0: print(f"  nodes {nodes}, stack {len(stack)}, depth {depth}, bound {bnd:.4f}, {time.time()-t0:.0f}s", flush=True)
    return worst_leaf == np.inf, nodes, worst_leaf


if __name__ == "__main__":
    th, L, D = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
    P = Problem(th, L, D)
    print(f"K({th}, {L}), h2 {P.h2:.4f}, grid {D} deg: root bound {P.bound({0: True}):.4f}, "
          f"all-tiny-window bound {P.bound({r: (r == 0) for r in range(P.M)}):.4f}  (zeta {ZETA:.4f})", flush=True)
    t0 = time.time()
    ok, nodes, info = bnb(P)
    print(f"result: {'ALL BRANCHES >= zeta' if ok else 'not closed'}; nodes {nodes}; {info}; {time.time() - t0:.0f}s")
