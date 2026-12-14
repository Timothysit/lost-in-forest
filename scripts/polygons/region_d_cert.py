"""Convex part of Theorem T' (proof notes §13): the non-low ledger bound of lemma_d_cert.py, certified for every
isosceles trapezoid with (b, l) in a box, by running the same interval certificate with the trapezoid parameters as
arb balls (b in [b0, b1], l in [l0, l1], x1 = xr in [(b0 - l1)/2, (b1 - l0)/2]; x1 and xr are treated as independent
balls, which only enlarges the set covered). Boxes that fail are split in four, down to a minimum size.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time, warnings
from fractions import Fraction as Fr
from multiprocessing import Pool
from flint import arb
import lemma_d_cert as L
from region_nc_cert import B0, B1, L0, SLOPE, inside

ZONES = ["G1", "G4", "P1", "G2", "G3", "P2", "OFFa", "OFFb"]


def ball(lo, hi):
    return arb(str(lo.numerator)) / lo.denominator if lo == hi else \
        (arb(lo.numerator) / lo.denominator).union(arb(hi.numerator) / hi.denominator)


def certify_box(args):
    try:
        return _certify_box(args)
    except AssertionError as e:                  # a NaN bound (ball too wide): treat as a failure, split the box
        return args[0], False, f"assertion: {e}"


def _certify_box(args):
    box, h, K = args
    warnings.filterwarnings("ignore")
    b0, b1, l0, l1 = box
    x1 = ball((b0 - l1) / 2, (b1 - l0) / 2)
    tr = (ball(b0, b1), ball(l0, l1), x1, False, x1, ball(b0 - l1, b1 - l0))     # isosceles: xr = x1
    worst, gam = -1.0, {}
    for z in ZONES:
        n = len(list(L.zone_cells(z, h)))
        for i in range(n):
            r = L.run((tr, z, i, h, K))
            if not r[1]:
                return box, False, f"{z} cell {i}: {r[4] or r[2]}"
            worst = max(worst, r[2])
            if (z == "G1" and i == 0) or (z == "G4" and i == n - 1):
                gam[z] = r[3]
    for zn, g in (("TR1", gam["G1"]), ("TR2", gam["G4"])):
        t = L.tr_check(tr, g, zn)
        if not t[0]:
            return box, False, f"{zn}: Lemma P fails"
        if L.f(t[2]) < L.f(L.PI / 2 - L.PHI - 2 * L.PSI) - 1e-12:
            for i in range(len(list(L.zone_cells(zn, h, t[2])))):
                r = L.run((tr, zn, i, h, K, t[2]))
                if not r[1]:
                    return box, False, f"{zn} rest cell {i}: {r[2]}"
    return box, True, f"worst cell margin {worst:+.2e}, gamma {gam['G1']:.3f}/{gam['G4']:.3f}"


if __name__ == "__main__":
    step = Fr(sys.argv[1]) if len(sys.argv) > 1 else Fr("0.1")
    minstep = Fr(sys.argv[2]) if len(sys.argv) > 2 else Fr("0.0125")
    h = float(sys.argv[3]) if len(sys.argv) > 3 else 0.01
    K = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    boxes = []
    b = B0
    while b < B1:
        l = L0
        while l < b + step - SLOPE:
            bx = (b, min(b + step, B1), l, l + step)
            if inside(bx):
                boxes.append(bx)
            l += step
        b += step
    t0 = time.time(); done = 0
    with Pool(4) as pool:
        while boxes:
            res = pool.map(certify_box, [(bx, h, K) for bx in boxes], chunksize=1)
            boxes = []
            for bx, ok, msg in res:
                if ok:
                    done += 1
                else:
                    b0, b1, l0, l1 = bx
                    if b1 - b0 <= minstep:
                        print("FAILED box", [float(x) for x in bx], msg); sys.exit(1)
                    bm, lm = (b0 + b1) / 2, (l0 + l1) / 2
                    boxes += [x for x in [(b0, bm, l0, lm), (bm, b1, l0, lm), (b0, bm, lm, l1), (bm, b1, lm, l1)] if inside(x)]
            print(f"certified {done} boxes, {len(boxes)} to split ({time.time() - t0:.0f} s)", flush=True)
    print(f"all boxes certified: region {float(B0)} <= b <= {float(B1)}, {float(L0)} <= l <= b - {float(SLOPE)}; "
          f"{done} boxes (h = {h}, K = {K}; {time.time() - t0:.0f} s)")
