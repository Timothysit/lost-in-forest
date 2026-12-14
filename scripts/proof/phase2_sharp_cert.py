"""Certificate for Proposition S' (sharpness of Theorem P's boundary max(a, b) = 2 t1(s); proof notes §15.7).

Band: 2 psi <= s <= 2 g*, and the larger angle exceeds 2 t1(s) by at most 1 deg, i.e. 4 t1 - s < |d| <= 4 t1 - s + 2
(d = a - b, degrees). On boxes covering the band, certify:
  (E) the tilted truncated caliper Gamma_{a,b} escapes T(a, b)   (check_box of phase2_escape_cert.py, unchanged);
  (C3) with beta the larger angle (d < 0; d > 0 is the mirror image), for every theta in [t1 + beta, t1 + beta + 1 deg]:
       90 - s < theta, theta + 1 deg <= 90 + d, and C1.u_theta > 1  (so width_Gamma(theta) = C1.u_theta > 1).
Cases 1 and 2 of the sharpness argument are analytic (proof notes).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math, time
from multiprocessing import Pool
import phase2_escape_cert as E
from phase2_escape_cert import arb, ball, PI, DEG, PSI, geometry, check_box, dot, u

ONE = DEG                                             # 1 degree


def in_band(box, pad=1e-6):
    s0, s1, d0, d1 = box
    t1lo = math.asin(math.cos(math.radians(s1)) / 2); t1hi = math.asin(math.cos(math.radians(s0)) / 2)
    lo = math.degrees(4 * t1lo) - s1                  # min over the box of 4 t1 - s
    hi = math.degrees(4 * t1hi) - s0 + 2              # max over the box of 4 t1 - s + 2
    dmin = min(abs(d0), abs(d1)) * (d0 * d1 > 0); dmax = max(abs(d0), abs(d1))
    return dmax >= lo - pad and dmin <= hi + pad


def check_c3(box):
    s0, s1, d0, d1 = box
    s = ball(s0, s1) * DEG; d = ball(d0, d1) * DEG
    a, b = (s + d) / 2, (s - d) / 2
    G = geometry(a, b)
    th = G["t1"] + b + ball(0, 1) * DEG               # theta in [t1 + beta, t1 + beta + 1 deg]
    if not (th > PI / 2 - s): return False, "theta <= 90 - s"
    if not (G["t1"] + b + 2 * ONE <= PI / 2 + d): return False, "theta + 1 > 90 + d"
    v = dot(G["C1"], u(th)) - 1
    if not v > 0: return False, f"C1.u - 1 = {v}"
    return True, float(v.lower())


def job(box):
    out = []; todo = [box]
    while todo:
        bx = todo.pop()
        if not in_band(bx): continue
        ok, info = check_box(bx)
        if ok and bx[3] <= 0:                         # beta the larger angle: also Case 3
            ok, info = check_c3(bx)
        if ok: out.append((bx, True, info)); continue
        s0, s1, d0, d1 = bx
        if s1 - s0 < 1e-3: out.append((bx, False, info)); continue
        sm, dm = (s0 + s1) / 2, (d0 + d1) / 2
        todo += [(s0, sm, d0, dm), (sm, s1, d0, dm), (s0, sm, dm, d1), (sm, s1, dm, d1)]
    return out


if __name__ == "__main__":
    S0 = 2 * float(PSI.mid()) * 180 / math.pi - 1e-6
    S1 = 59.2493
    ds, dd = 0.25, 0.5
    boxes = []
    s = S0
    while s < S1:
        d = -16.0
        while d < 16.0:
            bx = (s, min(s + ds, S1), d, d + dd)
            if in_band(bx): boxes.append(bx)
            d += dd
        s += ds
    t = time.time()
    with Pool(3) as p:
        res = [r for rs in p.map(job, boxes) for r in rs]
    bad = [r for r in res if not r[1]]
    c3 = [r[2] for r in res if r[1] and isinstance(r[2], float)]
    print(f"{len(boxes)} initial boxes -> {len(res)} final; failures {len(bad)}; {time.time() - t:.0f} s")
    print(f"Case 3: min certified C1.u - 1 = {min(c3):.4f} over {len(c3)} boxes with beta the larger angle")
    for r in bad[:10]: print("  FAIL", r)
    if not bad: print("CERTIFIED: Gamma escapes T on the band, and Case 3's width bound holds")
