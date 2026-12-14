"""Lean-oriented version of the five-point certificate, in k-space (k = cot of the arm angle).

Statement certified (and later checked in Lean):
  For all real kL, kR with  kL >= C1, kR >= C1, kL*kR - 1 >= C2*(kL + kR)   [contains the angle region S]
  and every z in the domain  xF, d, s >= 0, 0 <= yB, yD <= h <= H,
  and every one of the 14 exceptional orders o:   chain_o(kL, kR, z) > Z.
Constants: C1 = 152/100 <= cot(2 phi) = 1.52602..., C2 = 69/100 <= cot(2 psi) = 0.69733...,
           Z = 229/100 > zeta = 2.27829..., H = 95/100 >= Z/(1+sqrt 2) = 0.94856...

Cover: boxes [k_i, k_{i+1}] x [k_j, k_{j+1}] over the breakpoints K (C1 = K[0] < ... < K[-1] = KMAX). Points with
kL > KMAX or kR > KMAX satisfy kL + kR > KMAX + C1 >= Z/(1-H): trivial bound. Each box is discharged by
  'empty'  : f(kL_hi, kR_hi) < 0 where f = kL kR - 1 - C2 (kL + kR) (f is increasing on the box),
  'trivial': (kL_lo + kR_lo)(1 - H) > Z  (every chain passes through B and D),
  'cert'   : per order, rational q (|q_i|^2 <= 1) such that at each of the 4 k-corners the dot-sum
             Lin(z) = sum_i q_i . (P_{i+1} - P_i) has nonnegative recession slopes in xF, d, s and value > Z at the
             5 vertices of the pyramid {0 <= yB, yD <= h <= H} (xF = d = s = 0).
All checks are exact rational arithmetic, identical to the Lean checker (LeanCert/).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, os, json
from fractions import Fraction as Fr
import numpy as np
from lif.fivepoint import exceptional_orders
from certify_fivepoint import cell_q

DEN = 10**5


def rationalise(q):
    """Rational vectors with denominators <= DEN and |q|^2 <= 1 (exactly)."""
    out = []
    for v in q:
        x, y = (Fr(float(c)).limit_denominator(DEN) for c in v)
        while x * x + y * y > 1:
            x = Fr(int(x * DEN) - (1 if x > 0 else -1), DEN) if x != 0 else x
            y = Fr(int(y * DEN) - (1 if y > 0 else -1), DEN) if y != 0 else y
        out.append((x, y))
    return out

C1, C2, Z, H = Fr(152, 100), Fr(69, 100), Fr(229, 100), Fr(95, 100)
# Theorem P (proof notes §15): the region {a, b <= 2 phi, a + b <= 4 t1(a + b)} lies in cot(a + b) >= 55/100 (a + b <=
# 61.2 deg; proved in LeanCert/AnglesP.lean with slack); run with LIF_C2=55/100 LIF_OUT=results/kspace_certificate_P.json
C2 = Fr(os.environ.get("LIF_C2", str(C2)))
OUT = os.environ.get("LIF_OUT", "results/kspace_certificate.json")
ORDERS = exceptional_orders()
LABELS = "FBMDT"


def P(lab, kL, kR, z):
    xF, d, yB, yD, s, h = z
    return {"F": (xF, 0), "T": (xF + d, 0), "B": (kL * yB, yB), "D": (kL + kR - kR * yD, yD),
            "M": (kL * h + s, h)}[lab]


def dotsum(o, q, kL, kR, z):
    tot = Fr(0)
    for i in range(4):
        (ax, ay), (bx, by) = P(o[i], kL, kR, z), P(o[i + 1], kL, kR, z)
        tot += q[i][0] * (bx - ax) + q[i][1] * (by - ay)
    return tot


ZERO = (Fr(0),) * 6
VERTS = [ZERO] + [(Fr(0), Fr(0), yb, yd, Fr(0), H) for yb in (Fr(0), H) for yd in (Fr(0), H)]
REC = [(Fr(1), 0, 0, 0, 0, 0), (0, Fr(1), 0, 0, 0, 0), (0, 0, 0, 0, Fr(1), 0)]


def check_cert(o, q, kLs, kRs):
    if any(x * x + y * y > 1 for x, y in q):
        return None
    worst = None
    for kL in kLs:
        for kR in kRs:
            base = dotsum(o, q, kL, kR, ZERO)
            for e in REC:
                if dotsum(o, q, kL, kR, tuple(Fr(c) for c in e)) - base < 0:
                    return None
            v = min(dotsum(o, q, kL, kR, w) for w in VERTS)
            worst = v if worst is None else min(worst, v)
    return worst


def breakpoints():
    # k = cot(theta) for theta in degrees, descending angle -> ascending k; rational, rounded to 1e-4
    thetas = [33.25] + list(np.arange(32.0, 1.0, -1.5))
    ks = sorted({Fr(round(1 / np.tan(np.radians(t)), 4)).limit_denominator(10000) for t in thetas})
    ks = [k for k in ks if k > C1]
    return [C1] + ks + [Fr(46)]


def box_job(args):
    i, j, K = args
    kl0, kl1, kr0, kr1 = K[i], K[i + 1], K[j], K[j + 1]
    f = kl1 * kr1 - 1 - C2 * (kl1 + kr1)
    if f < 0:
        return dict(i=i, j=j, kind="empty")
    if (kl0 + kr0) * (1 - H) > Z:
        return dict(i=i, j=j, kind="trivial")
    certs = []
    for o in ORDERS:
        q, _ = cell_q(o, (kl0, kl1), (kr0, kr1), H=float(H), delta=1e-3)
        qr = rationalise(q)
        v = check_cert(o, qr, (kl0, kl1), (kr0, kr1))
        if v is None or v <= Z:
            return dict(i=i, j=j, kind="FAIL", order=o, value=None if v is None else float(v))
        certs.append(dict(order=o, q=[[str(x), str(y)] for x, y in qr], bound=float(v)))
    return dict(i=i, j=j, kind="cert", certs=certs, bound=min(c["bound"] for c in certs))


if __name__ == "__main__":
    from multiprocessing import Pool
    K = breakpoints()
    assert (K[-1] + C1) * (1 - H) > Z, "KMAX too small for the trivial bound"
    n = len(K) - 1
    with Pool(4) as p:
        boxes = p.map(box_job, [(i, j, K) for i in range(n) for j in range(n)])
    kinds = {k: sum(b["kind"] == k for b in boxes) for k in ("empty", "trivial", "cert", "FAIL")}
    print(f"{len(K)} breakpoints, {len(boxes)} boxes: {kinds}")
    fails = [b for b in boxes if b["kind"] == "FAIL"]
    for b in fails[:10]:
        print("FAIL", K[b["i"]], K[b["i"] + 1], K[b["j"]], K[b["j"] + 1], b["order"], b["value"])
    if not fails:
        w = min((b for b in boxes if b["kind"] == "cert"), key=lambda b: b["bound"])
        print(f"worst certified bound {w['bound']:.5f} > Z = {float(Z)} on box "
              f"kL in [{float(K[w['i']]):.4f},{float(K[w['i']+1]):.4f}], kR in [{float(K[w['j']]):.4f},{float(K[w['j']+1]):.4f}]")
    json.dump(dict(C1=str(C1), C2=str(C2), Z=str(Z), H=str(H), K=[str(k) for k in K], boxes=boxes),
              open(OUT, "w"))
