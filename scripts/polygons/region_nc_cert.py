"""Lemma NC over boxes of isosceles trapezoids (proof notes §13, Theorem T'): exact certificates valid for every
(b, l) in a box [b0, b1] x [l0, l1] with x1 = xr = (b - l)/2.

Relaxation: since y >= 0 and h >= 0, the constraints G1, G2 of every trapezoid in the box imply
  G1': (x_R - x_L) + x1max y_L + xrmax y_R >= bmin,
  G2': (b - l)max h + (x_R' - x_L') - x1min y_R' - xrmin y_L' >= bmin,
which have rational coefficients. One exact certificate per order for this system (nonconvex_cert.py's method)
therefore covers the whole box. Boxes that fail are split in four, down to a minimum size.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time
from fractions import Fraction as Fr
from multiprocessing import Pool
import nonconvex_cert as N

B0, B1, L0, SLOPE = Fr(3), Fr("3.9"), Fr("0.3"), Fr("1.6")      # region: B0 <= b <= B1, L0 <= l <= b - SLOPE


def cons_box(b0, b1, l0, l1):
    x1min, x1max = (b0 - l1) / 2, (b1 - l0) / 2
    C = []
    for n in ("L", "R", "Lp", "Rp"):
        C.append(({f"y{n}": 1}, Fr(0)))
        C.append(({"h": 1, f"y{n}": -1}, Fr(0)))
    C += [({"xT": 1}, Fr(0)), ({"h": -1}, -N.HBAR), ({"h": 1}, Fr(0)),
          ({"xR": 1, "xL": -1, "yL": x1max, "yR": x1max}, b0),
          ({"h": b1 - l0, "xRp": 1, "xLp": -1, "yRp": -x1min, "yLp": -x1min}, b0)]
    return C


def box_job(box):
    b0, b1, l0, l1 = box
    N.constraints = lambda *a: cons_box(b0, b1, l0, l1)       # certify() calls constraints(b, l, x1)
    worst = None
    for o in N.orders():
        _, bound, ok, _ = N.certify((o, (None, None, None)))
        if not ok:
            return box, False, bound, o
        worst = bound if worst is None else min(worst, bound)
    return box, True, worst, None


def inside(box):
    b0, b1, l0, l1 = box
    return l0 <= b1 - SLOPE and l1 >= L0 and b0 <= B1 and b1 >= B0


if __name__ == "__main__":
    step = Fr(sys.argv[1]) if len(sys.argv) > 1 else Fr("0.1")
    minstep = Fr(sys.argv[2]) if len(sys.argv) > 2 else Fr("0.0125")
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
    t0 = time.time(); done, worst = 0, None
    with Pool(4) as pool:
        while boxes:
            res = pool.map(box_job, boxes)
            boxes = []
            for bx, ok, bound, o in res:
                if ok:
                    done += 1; worst = bound if worst is None else min(worst, bound)
                else:
                    b0, b1, l0, l1 = bx
                    if b1 - b0 <= minstep:
                        print("FAILED box", [float(x) for x in bx], "order", o, "bound", float(bound)); sys.exit(1)
                    bm, lm = (b0 + b1) / 2, (l0 + l1) / 2
                    boxes += [x for x in [(b0, bm, l0, lm), (bm, b1, l0, lm), (b0, bm, lm, l1), (bm, b1, lm, l1)] if inside(x)]
            print(f"certified {done} boxes, {len(boxes)} to split ({time.time() - t0:.0f} s)", flush=True)
    print(f"all boxes certified: region {float(B0)} <= b <= {float(B1)}, {float(L0)} <= l <= b - {float(SLOPE)}; "
          f"{done} boxes; worst bound {float(worst):.4f} > zeta ({time.time() - t0:.0f} s)")
