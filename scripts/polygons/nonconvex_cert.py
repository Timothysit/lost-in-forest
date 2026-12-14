"""Exact certificate for the non-convex case of Conjecture T (proof §13, step (2)), on the 19 trapezoids of
lemma_d_cert.log.

Setting (from the general lemmas, §6-7): a non-convex standard escape path of length < zeta has a Lambda-gap FT with
an opposite hull vertex M (on the support line parallel to FT, at height h), F < M < T in time, and h < hbar :=
zeta/(1+sqrt 2) (two-gap estimate). Put F = (0, 0), T = (x_T, 0) with x_T >= 0 (time reversal), hull in 0 <= y <= h.
Since h < 1 the path fits in the width strip both with FT on the base line and with FT on the top line, so it must
escape the leg triangle T1 at both rotations. With cot a1 = x1, cot b1 = xr = b - x1 - l, the two escape criteria
read (multiplied by b - l)
    G1:  (x_R - x_L) + x1 y_L + xr y_R >= b            (FT on the base line; L, R support the legs)
    G2:  (b - l) h + (x_R' - x_L') - x1 y_R' - xr y_L' >= b   (FT on the top line)
for some path vertices L, R, L', R'. The path visits F, M, T, L, R, L', R' in some order with F < M < T, so
len >= max(chain through the seven points in that order, (1 + sqrt 2) h).

Claim: for every order, max(chain, (1+sqrt2) h) > zbar >= zeta. Certificate per order: lambda in [0, 1] and rational
vectors w_i with |w_i| <= lambda (so lambda*chain >= sum w_i.(P_{i+1} - P_i)), and multipliers y >= 0 of the linear
constraints with A^T y = c(w, lambda) up to an exactly computed residual rho. If chain <= zbar then every point lies
within zbar of F, so |rho.v| <= |rho|_1 zbar, and max(...) >= lambda chain + (1-lambda) rlow h >= beta.y - |rho|_1 zbar.
The script checks beta.y - |rho|_1 zbar > zbar exactly (fractions); rlow <= 1+sqrt2 and zbar, hbar are outward
rational bounds from 100-bit ball arithmetic.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import itertools, time, warnings
from fractions import Fraction as Fr
from multiprocessing import Pool
import numpy as np, cvxpy as cp
from flint import arb, ctx
warnings.filterwarnings("ignore")

ctx.prec = 100
_PHI = (arb(1) / 6 + arb(4) / 3 * ((arb(17) / 64).asin() / 3).sin()).asin()
_PSI = (arb(1) / (2 * _PHI.cos())).atan()
_ZETA = 2 * (arb.pi() / 2 - _PHI - 2 * _PSI + _PHI.tan() + _PSI.tan())
def _ub(x): return Fr(str(x.upper().mid().str(30, radius=False))) + Fr(1, 10 ** 25)
def _lb(x): return Fr(str(x.lower().mid().str(30, radius=False))) - Fr(1, 10 ** 25)
ZBAR = _ub(_ZETA)
RLOW = _lb(1 + arb(2).sqrt())
HBAR = _ub(_ZETA / (1 + arb(2).sqrt()))
assert ZBAR > Fr("2.27829") and ZBAR < Fr("2.2783") and RLOW < Fr("2.41422") and HBAR < Fr("0.9438")

NAMES = ["F", "M", "T", "L", "R", "Lp", "Rp"]
# variables (F = (0,0), y_T = 0, y_M = h are substituted)
VARS = ["xM", "xT", "xL", "yL", "xR", "yR", "xLp", "yLp", "xRp", "yRp", "h"]
VI = {v: i for i, v in enumerate(VARS)}


def coords(name):
    """(x, y) of a point as linear forms: dicts var -> coefficient."""
    return {"F": ({}, {}), "M": ({"xM": 1}, {"h": 1}), "T": ({"xT": 1}, {}),
            "L": ({"xL": 1}, {"yL": 1}), "R": ({"xR": 1}, {"yR": 1}),
            "Lp": ({"xLp": 1}, {"yLp": 1}), "Rp": ({"xRp": 1}, {"yRp": 1})}[name]


def constraints(b, l, x1):
    """Linear constraints a.v >= beta as (dict, beta), all rational."""
    b, l, x1 = Fr(b), Fr(l), Fr(x1); xr = b - x1 - l
    C = []
    for n in ("L", "R", "Lp", "Rp"):
        C.append(({f"y{n}": 1}, Fr(0)))                    # y >= 0
        C.append(({"h": 1, f"y{n}": -1}, Fr(0)))           # y <= h
    C.append(({"xT": 1}, Fr(0)))                           # x_T >= x_F
    C.append(({"h": -1}, -HBAR))                           # h <= hbar
    C.append(({"h": 1}, Fr(0)))                            # h >= 0
    C.append(({"xR": 1, "xL": -1, "yL": x1, "yR": xr}, b))                       # G1
    C.append(({"h": b - l, "xRp": 1, "xLp": -1, "yRp": -x1, "yLp": -xr}, b))     # G2
    return C


def orders():
    for perm in itertools.permutations(NAMES):
        if perm.index("F") < perm.index("M") < perm.index("T"):
            yield perm


def certify(args):
    order, (b, l, x1) = args
    C = constraints(b, l, x1)
    A = np.array([[float(a.get(v, 0)) for v in VARS] for a, _ in C]); beta = np.array([float(be) for _, be in C])
    n = len(order) - 1
    # incidence: coefficient of segment i's vector w_i on each variable: -w_i at order[i], +w_i at order[i+1]
    y = cp.Variable(len(C), nonneg=True); w = cp.Variable((n, 2)); lam = cp.Variable()
    cvec = [0] * len(VARS)
    for i in range(n):
        for k, sgn in ((order[i], -1), (order[i + 1], 1)):
            cx, cy = coords(k)
            for v, co in cx.items(): cvec[VI[v]] = cvec[VI[v]] + sgn * co * w[i, 0]
            for v, co in cy.items(): cvec[VI[v]] = cvec[VI[v]] + sgn * co * w[i, 1]
    cvec[VI["h"]] = cvec[VI["h"]] + (1 - lam) * float(RLOW)
    cons = [A.T @ y == cp.hstack(cvec), lam >= 0, lam <= 1] + [cp.norm(w[i]) <= lam for i in range(n)]
    pr = cp.Problem(cp.Maximize(beta @ y), cons); pr.solve(solver=cp.CLARABEL)
    # exact verification with rounded values
    D = 10 ** 9
    lamQ = Fr(round(float(lam.value) * D), D)
    lamQ = min(max(lamQ, Fr(0)), Fr(1))
    yQ = [max(Fr(round(float(v) * D), D), Fr(0)) for v in y.value]
    wQ = []
    for i in range(n):
        wx, wy = Fr(round(float(w.value[i, 0]) * D), D), Fr(round(float(w.value[i, 1]) * D), D)
        s = wx * wx + wy * wy
        if s > lamQ * lamQ:                                   # shrink into the disc of radius lambda
            f = Fr(999999, 1000000) * lamQ / Fr(max(float(s), 1e-300) ** 0.5).limit_denominator(10 ** 12)
            wx, wy = wx * f, wy * f
            while wx * wx + wy * wy > lamQ * lamQ:
                wx, wy = wx * Fr(999, 1000), wy * Fr(999, 1000)
        wQ.append((wx, wy))
    cQ = [Fr(0)] * len(VARS)
    for i in range(n):
        for k, sgn in ((order[i], -1), (order[i + 1], 1)):
            cx, cy = coords(k)
            for v, co in cx.items(): cQ[VI[v]] += sgn * co * wQ[i][0]
            for v, co in cy.items(): cQ[VI[v]] += sgn * co * wQ[i][1]
    cQ[VI["h"]] += (1 - lamQ) * RLOW
    ATy = [sum(yQ[j] * C[j][0].get(v, 0) for j in range(len(C))) for v in VARS]
    rho = [ATy[j] - cQ[j] for j in range(len(VARS))]
    bound = sum(yQ[j] * C[j][1] for j in range(len(C))) - sum(abs(r) for r in rho) * ZBAR
    return order, bound, bound > ZBAR, float(pr.value)


if __name__ == "__main__":
    lines = open("results/logs/lemma_d_cert.log").read().splitlines()
    traps = []
    for s in lines:
        if "PASS" in s:
            kv = dict(x.split("=") for x in s.split()[:3]); traps.append((kv["b"], kv["l"], kv["x1"]))
    t0 = time.time(); allok = 0
    os_ = list(orders())
    with Pool(4) as pool:
        for tr in traps:
            res = pool.map(certify, [(o, tr) for o in os_], chunksize=20)
            worst = min(res, key=lambda r: r[1])
            ok = all(r[2] for r in res)
            allok += ok
            print(f"b={tr[0]} l={tr[1]} x1={tr[2]}: {'PASS' if ok else 'FAIL'}  {len(res)} orders; worst certified bound "
                  f"{float(worst[1]):.5f} > zbar {float(ZBAR):.5f} (order {' '.join(worst[0])}; float optimum {worst[3]:.5f})",
                  flush=True)
    print(f"{allok} of {len(traps)} trapezoids: every non-convex escape path has length > zeta "
          f"({time.time() - t0:.0f} s)")
