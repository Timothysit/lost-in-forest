"""Certified version of para_bnb.py (§17): every LP bound used to prune is verified by weak duality in ball arithmetic.

For  min c.h  s.t.  A h <= b, Aeq h = beq, lo <= h <= up  and HiGHS multipliers (lam <= 0, mu, nl >= 0, nu <= 0)
(clipped to their signs), every feasible h has
   c.h >= lam.b + mu.beq + nl.lo + nu.up - B |r|_1,   r = c - (A^T lam + Aeq^T mu + nl + nu),   B = max(|lo|, |up|),
evaluated in arb with all constants (cos, sin, tan of the grid step, h2 = L sin theta) as balls.
Box bounds: argue by contradiction, a class-(b) path of length < zeta has diam < zeta; with the gauge h_0 = h_{N/4} = 0
the hull lies within distance diam of a point with both coordinates in [-diam, 0], so |h_j| < 2 zeta < 5.
Infeasibility: minimise s subject to A h - s 1 <= b (same box, 0 <= s <= 100); a certified bound s* > 0 proves it.
Pruning a node needs: certified infeasible, or min over d of the certified bound >= ZETA_UP (a rigorous upper bound)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, time
from scipy.optimize import linprog
from flint import arb, ctx
from para_bnb import Problem

ctx.prec = 100
PI = arb.pi()
PHI = (arb(1) / 6 + arb(4) / 3 * ((arb(17) / 64).asin() / 3).sin()).asin()
PSI = (arb(1) / (2 * PHI.cos())).atan()
ZETA_A = PI - 2 * PHI - 4 * PSI + 2 * (2 * PSI).sin()
ZETA_UP = float(ZETA_A.upper()) + 1e-15
BOX = 5.0


class CertProblem(Problem):
    def __init__(self, theta_d, L, D_d):
        super().__init__(theta_d, L, D_d)
        D = arb(D_d) * PI / 180
        self.aD = D; self.ac = (D / 2).cos(); self.asinD = D.sin(); self.acosD = D.cos()
        self.ah2 = arb(L) * (arb(theta_d) * PI / 180).sin()
        self.aperP = 2 * (D / 2).tan()

    # exact (ball) versions of the matrices, built from the same sparsity pattern as the float ones
    def a_rows(self, state):
        """list of (row as dict j -> arb, rhs arb) for A h <= b; float A, b for the solver."""
        N, M = self.N, self.M
        rows = []
        for j in range(N):            # -edge_j <= 0
            rows.append(({(j - 1) % N: -1 / self.asinD, (j + 1) % N: -1 / self.asinD, j: 2 * self.acosD / self.asinD}, arb(0)))
        for r, inU in state.items():
            k = self.wk(r)
            if inU:
                rows.append(({k: arb(1), k + M: arb(1)}, arb(1)))
                kk = (k + self.kth) % M
                rows.append(({kk: arb(-1), kk + M: arb(-1)}, -self.ah2))
            else:
                rows.append(({k: arb(-1), k + M: arb(-1)}, arb(-1)))
        A = np.zeros((len(rows), N)); b = np.zeros(len(rows))
        for i, (row, rhs) in enumerate(rows):
            for j, v in row.items(): A[i, j] += float(v.mid())
            b[i] = float(rhs.mid())
        return rows, A, b

    def cert_lp(self, cobj_a, cobj_f, rows, A, b, extra_col=None):
        """Certified lower bound (arb) for min c.h over the node's polyhedron; extra_col: (column for s) aux LP."""
        N = self.N
        nvar = N + (1 if extra_col is not None else 0)
        Aeq = np.zeros((2, nvar)); Aeq[0, 0] = 1; Aeq[1, N // 4] = 1
        Af = A if extra_col is None else np.c_[A, -np.ones(len(A))]
        lo = [-BOX] * N + ([0.0] if extra_col is not None else []); up = [BOX] * N + ([100.0] if extra_col is not None else [])
        res = linprog(cobj_f, A_ub=Af, b_ub=b, A_eq=Aeq, b_eq=[0, 0], bounds=list(zip(lo, up)), method="highs")
        if res.status != 0: return None, res.status
        lam = np.minimum(res.ineqlin.marginals, 0); mu = res.eqlin.marginals
        nl = np.maximum(res.lower.marginals, 0); nu = np.minimum(res.upper.marginals, 0)
        # residual r = c - (A^T lam + Aeq^T mu + nl + nu), in arb
        r = [cobj_a[j] - arb(float(nl[j])) - arb(float(nu[j])) for j in range(nvar)]
        for i, (row, rhs) in enumerate(rows):
            if lam[i] == 0: continue
            li = arb(float(lam[i]))
            for j, v in row.items(): r[j] -= li * v
            if extra_col is not None: r[N] -= li * arb(-1)
        r[0] -= arb(float(mu[0])); r[N // 4] -= arb(float(mu[1]))
        val = arb(0)
        for i, (row, rhs) in enumerate(rows): val += arb(float(lam[i])) * rhs
        for j in range(nvar):
            val += arb(float(nl[j])) * arb(lo[j]) + arb(float(nu[j])) * arb(up[j])
        Bmax = max(BOX, 100.0 if extra_col is not None else BOX)
        resid = arb(0)
        for x in r: resid += abs(x)
        return val - arb(Bmax) * resid, 0

    def cert_bound(self, state):
        """('inf', proof) if certified infeasible; else certified min over d (float lower end)."""
        rows, A, b = self.a_rows(state)
        # feasibility first
        cs_a = [arb(0)] * self.N + [arb(1)]; cs_f = np.r_[np.zeros(self.N), 1.0]
        sv, st = self.cert_lp(cs_a, cs_f, rows, A, b, extra_col=True)
        if sv is not None and sv.lower() > 0: return float("inf")
        best = float("inf")
        for d in range(self.M):
            ca = [self.ac * self.aperP - (arb(1) / self.ac if j in (d, d + self.M) else arb(0)) for j in range(self.N)]
            cf = np.array([float(x.mid()) for x in ca])
            v, st = self.cert_lp(ca, cf, rows, A, b)
            if v is None: return -float("inf")          # solver trouble: cannot prune (conservative)
            best = min(best, float(v.lower()))
        return best


def bnb_cert(P, maxnodes=100000):
    M = P.M
    order = sorted(range(1, M), key=lambda r: min(r, M - r))
    stack = [({0: True}, 0)]; nodes = 0; leaves = []; worst_pruned = float("inf"); t0 = time.time()
    while stack:
        state, depth = stack.pop(); nodes += 1
        bnd = P.cert_bound(state)
        if bnd >= ZETA_UP:
            worst_pruned = min(worst_pruned, bnd); continue
        if depth == len(order) or nodes > maxnodes:
            leaves.append((bnd, state)); continue
        r = order[depth]
        for v in (False, True):
            s2 = dict(state); s2[r] = v; stack.append((s2, depth + 1))
    return nodes, leaves, worst_pruned, time.time() - t0


if __name__ == "__main__":
    th, L, D = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
    P = CertProblem(th, L, D)
    nodes, leaves, worst, dt = bnb_cert(P)
    print(f"K({th}, {L}) grid {D} deg: {nodes} nodes, {len(leaves)} unpruned leaves; smallest certified bound at a pruned "
          f"node {worst:.6f} vs zeta_up {ZETA_UP:.10f}; {dt:.0f}s")
    print("CERTIFIED: every class-(b) escape path has length >= zeta, so E(K) = zeta" if not leaves else "NOT certified")
