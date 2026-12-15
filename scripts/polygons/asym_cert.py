"""Theorem T' for non-isosceles trapezoids (proof notes §13): both box certificates on 3-D boxes in (b, l, u), where
u = x1 - (b - l)/2 is the offset of the top's centre (u >= 0; u < 0 is the mirror image).
  x1 = (b - l)/2 + u,  xr = (b - l)/2 - u.
Per box, certified:
  (W)  minimum width 1:  b0^2 > 1 + max(x1, xr)^2  (width across each leg exceeds 1);
  (A)  acute base angles: x1, xr > 0;
  (L)  low convex paths: Lemma L's bound b + min(0, 1 - x1) + min(0, 1 - xr) > ZBAR on the box (branchwise);
  (NC) non-convex paths: Lemma NC with box-extreme rational coefficients (as region_nc_cert.py), all 840 orders;
  (D)  convex paths, not low: lemma_d_cert.run with b, l, x1, xr, b - l as arb balls, in one of the two frames.
Usage: python asym_cert.py map            -> coarse map (no splitting), one line per box
       python asym_cert.py cert <region>  -> certify a region with adaptive splitting (see REGIONS)
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time, warnings
from fractions import Fraction as Fr
from multiprocessing import Pool
from flint import arb
import lemma_d_cert as L
import nonconvex_cert as N

ZONES = ["G1", "G4", "P1", "G2", "G3", "P2", "OFFa", "OFFb"]


def ball(lo, hi):
    return (arb(lo.numerator) / lo.denominator).union(arb(hi.numerator) / hi.denominator)


def xs(box):
    b0, b1, l0, l1, u0, u1 = box
    return (b0 - l1) / 2 + u0, (b1 - l0) / 2 + u1, (b0 - l1) / 2 - u1, (b1 - l0) / 2 - u0   # x1lo, x1hi, xrlo, xrhi


def elementary(box):
    b0, b1, l0, l1, u0, u1 = box
    x1lo, x1hi, xrlo, xrhi = xs(box)
    if not (x1lo > 0 and xrlo > 0): return False, "A"
    if not (b0 * b0 > 1 + max(x1hi, xrhi) ** 2): return False, "W"
    # Lemma L: b + min(0, 1 - x1) + min(0, 1 - xr) = min(b, b + A, b + B, b + A + B) with A = 1 - x1, B = 1 - xr;
    # each branch is linear in (b, l, u): b, (b + l)/2 + 1 - u, (b + l)/2 + 1 + u, 2 + l (uses x1 + xr = b - l).
    lowL = min(b0, (b0 + l0) / 2 + 1 - u1, (b0 + l0) / 2 + 1 + u0, 2 + l0)
    if not (lowL > N.ZBAR): return False, "L"
    return True, ""


def cons_box(box):
    b0, b1, l0, l1, u0, u1 = box
    x1lo, x1hi, xrlo, xrhi = xs(box)
    C = []
    for n in ("L", "R", "Lp", "Rp"):
        C.append(({f"y{n}": 1}, Fr(0)))
        C.append(({"h": 1, f"y{n}": -1}, Fr(0)))
    C += [({"xT": 1}, Fr(0)), ({"h": -1}, -N.HBAR), ({"h": 1}, Fr(0)),
          ({"xR": 1, "xL": -1, "yL": x1hi, "yR": xrhi}, b0),
          ({"h": b1 - l0, "xRp": 1, "xLp": -1, "yRp": -x1lo, "yLp": -xrlo}, b0)]
    return C


def nc_box(box):
    N.constraints = lambda *a: cons_box(box)
    worst = None
    for o in N.orders():
        _, bound, ok, _ = N.certify((o, (None, None, None)))
        if not ok:
            return False, float(bound)
        worst = bound if worst is None else min(worst, bound)
    return True, float(worst)


def d_box(box, h, K, mirror):
    b0, b1, l0, l1, u0, u1 = box
    x1lo, x1hi, xrlo, xrhi = xs(box)
    tr = (ball(b0, b1), ball(l0, l1), ball(x1lo, x1hi), mirror, ball(xrlo, xrhi), ball(b0 - l1, b1 - l0))
    gam = {}
    try:
        for z in ZONES:
            n = len(list(L.zone_cells(z, h)))
            for i in range(n):
                r = L.run((tr, z, i, h, K))
                if not r[1]:
                    return False, f"{z} cell {i}"
                if (z == "G1" and i == 0) or (z == "G4" and i == n - 1):
                    gam[z] = r[3]
        for zn, g in (("TR1", gam["G1"]), ("TR2", gam["G4"])):
            t = L.tr_check(tr, g, zn)
            if not t[0]:
                return False, f"{zn}: Lemma P"
            if L.f(t[2]) < L.f(L.PI / 2 - L.PHI - 2 * L.PSI) - 1e-12:
                for i in range(len(list(L.zone_cells(zn, h, t[2])))):
                    r = L.run((tr, zn, i, h, K, t[2]))
                    if not r[1]:
                        return False, f"{zn} rest cell {i}"
    except AssertionError as e:
        return False, f"NaN ({e})"
    return True, ""


def check(args):
    box, h, K = args
    warnings.filterwarnings("ignore")
    ok, why = elementary(box)
    if not ok: return box, False, "elementary " + why, None
    ok, nb = nc_box(box)
    if not ok: return box, False, f"NC {nb:.4f}", nb
    for mirror in (False, True):
        ok, why = d_box(box, h, K, mirror)
        if ok: return box, True, f"D frame {'mirror' if mirror else 'plain'}", nb
    return box, False, "D " + why, nb

# Candidate region R' (u >= 0, i.e. x1 >= xr; u <= 0 is the mirror image):
#   3 <= b <= 3.8,  l >= 0.3,  xr = (b - l)/2 - u >= 0.8,  l + xr = (b + l)/2 - u >= 1.7.
RB0, RB1, RL0, XR0, LXR0 = Fr(3), Fr("3.8"), Fr("0.3"), Fr("0.8"), Fr("1.7")


def meets(box):
    """Does the (closed) box meet R'?  Conservative (may say yes for a box that only touches nothing): checks that the
    box's most favourable corner satisfies each constraint."""
    b0, b1, l0, l1, u0, u1 = box
    return (b0 <= RB1 and b1 >= RB0 and l1 >= RL0 and u1 >= 0
            and u0 <= (b1 - l0) / 2 - XR0 and u0 <= (b1 + l1) / 2 - LXR0)


def split(box):
    b0, b1, l0, l1, u0, u1 = box
    bm, lm, um = (b0 + b1) / 2, (l0 + l1) / 2, (u0 + u1) / 2
    return [(x0, x1, y0, y1, z0, z1) for x0, x1 in ((b0, bm), (bm, b1)) for y0, y1 in ((l0, lm), (lm, l1))
            for z0, z1 in ((u0, um), (um, u1))]


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "map"
    h, K = 0.01, 60
    if mode == "remap":                                      # rerun the boxes of a log whose line contains argv[2]
        import re
        key = sys.argv[2]
        boxes = []
        for line in open("results/logs/asym_map.log"):
            if key in line:
                v = [Fr(x).limit_denominator(1000) for x in re.findall(r"[\d.]+", line.split(":")[0])]
                boxes.append(tuple(v[:6]))
        with Pool(4) as pool:
            for box, ok, why, nb in pool.imap(check, [(bx, h, K) for bx in boxes], chunksize=1):
                print(f"b {float(box[0]):.2f}-{float(box[1]):.2f} l {float(box[2]):.2f}-{float(box[3]):.2f} "
                      f"u {float(box[4]):.3f}-{float(box[5]):.3f}: {'PASS' if ok else 'fail'} ({why})"
                      + (f" NC {nb:.4f}" if nb else ""), flush=True)
    if mode == "cert":
        db, dl, du = Fr("0.1"), Fr("0.1"), Fr("0.05")
        minstep = Fr(sys.argv[2]) if len(sys.argv) > 2 else Fr("0.0125")
        boxes = []
        b = RB0
        while b < RB1:
            l = RL0
            while l < b:
                u = Fr(0)
                while u < (b + db) / 2:
                    bx = (b, b + db, l, l + dl, u, u + du)
                    if meets(bx): boxes.append(bx)
                    u += du
                l += dl
            b += db
        t0 = time.time(); done = []; worst_nc = None; failed = 0
        with Pool(4) as pool:
            while boxes:
                res = pool.map(check, [(bx, h, K) for bx in boxes], chunksize=1)
                boxes = []
                for bx, ok, why, nb in res:
                    if ok:
                        done.append(bx); worst_nc = nb if worst_nc is None else min(worst_nc, nb)
                    elif bx[1] - bx[0] <= minstep:
                        failed += 1
                        print("FAILED box", [float(x) for x in bx], why, flush=True)
                    else:
                        boxes += [c for c in split(bx) if meets(c)]
                print(f"certified {len(done)} boxes, {len(boxes)} to split ({time.time() - t0:.0f} s)", flush=True)
        print(f"done: {len(done)} boxes certified; worst NC bound {worst_nc:.4f} ({time.time() - t0:.0f} s)")
        if failed:
            print(f"NOT CERTIFIED: {failed} boxes failed at the minimum size"); sys.exit(1)
    if mode == "map":
        db, dl, du = Fr("0.1"), Fr("0.1"), Fr("0.05")
        boxes = []
        b = Fr(3)
        while b < Fr("3.9"):
            l = Fr("0.3")
            while l + dl <= b - Fr("1.6") + Fr("1e-9"):
                u = Fr(0)
                while (b - l - dl) / 2 - (u + du) > Fr("0.05"):
                    boxes.append((b, b + db, l, l + dl, u, u + du)); u += du
                l += dl
            b += db
        t0 = time.time()
        with Pool(4) as pool:
            for box, ok, why, nb in pool.imap(check, [(bx, h, K) for bx in boxes], chunksize=1):
                print(f"b {float(box[0]):.2f}-{float(box[1]):.2f} l {float(box[2]):.2f}-{float(box[3]):.2f} "
                      f"u {float(box[4]):.3f}-{float(box[5]):.3f}: {'PASS' if ok else 'fail'} ({why})"
                      + (f" NC {nb:.4f}" if nb else ""), flush=True)
        print(f"{len(boxes)} boxes, {time.time() - t0:.0f} s")
