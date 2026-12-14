"""Exact certificates for the non-convex exclusion (Lemma NC) in the form checked by LeanCert/Trapezoid.lean.

Constants as in the Lean development: Z = 229/100 (> zeta), H = 95/100 (>= Z/(1+sqrt2)), r = 2414/1000 (<= 1+sqrt2).
Variables v = (xM, xT, xL, yL, xR, yR, xLp, yLp, xRp, yRp, h); F = (0,0), T = (xT, 0), M = (xM, h).
Constraints a_j . v >= beta_j (13, see CONS). Certificate per order: lam in [0,1], y >= 0, w_k (6 chain vectors) with
|w_k|^2 <= lam^2 and the exact identity  sum_k w_k.(P_{o(k+1)} - P_{o(k)}) + (1 - lam) r h = sum_j y_j a_j . v
(as linear forms), and sum_j y_j beta_j > Z. Writes ../results/nc_certificate.json (relative to the repo root).
"""
import os, sys, json, itertools, warnings
from fractions import Fraction as Fr
from multiprocessing import Pool
import numpy as np, cvxpy as cp
warnings.filterwarnings("ignore")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
Z, H, RR = Fr(229, 100), Fr(95, 100), Fr(2414, 1000)
NAMES = ["F", "M", "T", "L", "R", "Lp", "Rp"]
VARS = ["xM", "xT", "xL", "yL", "xR", "yR", "xLp", "yLp", "xRp", "yRp", "h"]
VI = {v: i for i, v in enumerate(VARS)}
PX = {"F": None, "M": "xM", "T": "xT", "L": "xL", "R": "xR", "Lp": "xLp", "Rp": "xRp"}
PY = {"F": None, "M": "h", "T": None, "L": "yL", "R": "yR", "Lp": "yLp", "Rp": "yRp"}


def cons(b, l, x1):
    xr = b - x1 - l
    C = []
    for n in ("L", "R", "Lp", "Rp"):
        C.append(({f"y{n}": 1}, Fr(0)))
        C.append(({"h": 1, f"y{n}": -1}, Fr(0)))
    C += [({"xT": 1}, Fr(0)), ({"h": -1}, -H),
          ({"xR": 1, "xL": -1, "yL": x1, "yR": xr}, b),
          ({"h": b - l, "xRp": 1, "xLp": -1, "yRp": -x1, "yLp": -xr}, b)]
    return [({k: Fr(v) for k, v in a.items()}, Fr(be)) for a, be in C]


def orders():
    return [p for p in itertools.permutations(NAMES) if p.index("F") < p.index("M") < p.index("T")]


def solve(order, C, margin=Fr(999, 1000)):
    A = np.array([[float(a.get(v, 0)) for v in VARS] for a, _ in C]); beta = np.array([float(be) for _, be in C])
    n = 6
    y = cp.Variable(len(C), nonneg=True); w = cp.Variable((n, 2)); lam = cp.Variable()
    cvec = [0] * 11
    for k in range(n):
        for p, sg in ((order[k], -1), (order[k + 1], 1)):
            if PX[p]: cvec[VI[PX[p]]] = cvec[VI[PX[p]]] + sg * w[k, 0]
            if PY[p]: cvec[VI[PY[p]]] = cvec[VI[PY[p]]] + sg * w[k, 1]
    cvec[VI["h"]] = cvec[VI["h"]] + (1 - lam) * float(RR)
    pr = cp.Problem(cp.Maximize(beta @ y), [A.T @ y == cp.hstack(cvec), lam >= 0, lam <= 1] +
                    [cp.norm(w[k]) <= float(margin) * lam for k in range(n)])
    pr.solve(solver=cp.CLARABEL)
    return float(lam.value), [float(v) for v in y.value], np.array(w.value)


def exact(order, C, lam_f, y_f, w_f, D=10 ** 6):
    lam = min(Fr(1), max(Fr(0), Fr(round(lam_f * D), D)))
    y = [max(Fr(0), Fr(round(v * D), D)) for v in y_f]
    g = [sum(y[j] * C[j][0].get(v, 0) for j in range(len(C))) for v in VARS]     # A^T y
    g[VI["h"]] -= (1 - lam) * RR
    # coefficient at point o_k of coordinate c is w_{k-1}.c - w_k.c (w_{-1} = w_6 = 0); solve by telescoping
    w = [[None, None] for _ in range(6)]
    for c, PC in ((0, PX), (1, PY)):
        free = [k for k in range(7) if PC[order[k]] is None]          # points with no equation in this coordinate
        lo_, hi_ = free[0], free[-1]
        acc = Fr(0)                                                    # front: w_{k} = w_{k-1} - g(o_k)
        for k in range(0, lo_):
            acc = acc - g[VI[PC[order[k]]]]; w[k][c] = acc
        acc = Fr(0)                                                    # back: w_{k-1} = w_k + g(o_k)
        for k in range(6, hi_, -1):
            acc = acc + g[VI[PC[order[k]]]]; w[k - 1][c] = acc
        # middle (between the first and last free points): one free value per stretch between free points
        for a_, b_ in zip(free[:-1], free[1:]):
            acc = Fr(round(w_f[a_, c] * D), D)
            w[a_][c] = acc
            for k in range(a_ + 1, b_):
                acc = acc - g[VI[PC[order[k]]]]; w[k][c] = acc
    # verify everything exactly
    ok = 0 <= lam <= 1 and all(v >= 0 for v in y) and all(a * a + b * b <= lam * lam for a, b in w)
    coef = [Fr(0)] * 11
    for k in range(6):
        for p, sg in ((order[k], -1), (order[k + 1], 1)):
            if PX[p]: coef[VI[PX[p]]] += sg * w[k][0]
            if PY[p]: coef[VI[PY[p]]] += sg * w[k][1]
    coef[VI["h"]] += (1 - lam) * RR
    ATy = [sum(y[j] * C[j][0].get(v, 0) for j in range(len(C))) for v in VARS]
    ok = ok and coef == ATy
    val = sum(y[j] * C[j][1] for j in range(len(C)))
    return ok and val > Z, val, lam, y, w


def job(args):
    order, tr = args
    C = cons(*[Fr(x) for x in tr])
    lam_f, y_f, w_f = solve(order, C)
    ok, val, lam, y, w = exact(order, C, lam_f, y_f, w_f)
    return order, ok, val, lam, y, w


if __name__ == "__main__":
    lines = open(os.path.join(ROOT, "results/logs/nonconvex_cert.log")).read().splitlines()
    traps = []
    for s in lines:
        if s.startswith("b="):
            kv = dict(x.rstrip(":").split("=") for x in s.split()[:3]); traps.append((kv["b"], kv["l"], kv["x1"]))
    out = []
    with Pool(4) as pool:
        for tr in traps:
            res = pool.map(job, [(o, tr) for o in orders()], chunksize=20)
            bad = [r for r in res if not r[1]]
            worst = min(r[2] for r in res)
            print(tr, "certified" if not bad else f"{len(bad)} FAILED", "worst bound %.5f > %s" % (float(worst), Z), flush=True)
            out.append({"b": tr[0], "l": tr[1], "x1": tr[2],
                        "certs": [{"order": list(o), "lam": str(lam), "y": [str(v) for v in y],
                                   "w": [[str(a), str(b)] for a, b in w]} for o, ok, val, lam, y, w in res]})
    json.dump(out, open(os.path.join(ROOT, "results/nc_certificate.json"), "w"))
