"""Isosceles ray past g* (proof notes §15.8): for g in [G0, G1] (degrees), the truncated caliper of T(g, g) with a chord
cut of angle eps at both arc ends still escapes, so E(T(g, g)) < L(2g) (by 2(eps - 2 sin(eps/2)) at least).

Cut curve: A -> T1 = u(t1) -> chord -> u(t1 + eps) -> arc about B over [t1 + eps, 90 - s] -> C1 -> C2 -> arc about A over
[90 + s, 180 - t1 - eps] -> A + u(180 - t1 - eps) -> chord -> A + u(180 - t1) -> B.  (s = 2g, a = b = g, d = 0.)
Same certificate as phase2_escape_cert.py (exact zeros factored out, generic lower bound elsewhere), with the arc ranges
shortened, the chord endpoints added as points, and the structural triples at the moved interval ends:
  at t1 + eps:          (u(t1 + eps), B, B)      -> exactly 1 (a point of the unit circle about B);
  at 180 - t1 - eps:    (A + u(180 - t1 - eps), A, A) -> exactly 1 (balance).
Each g-box gets its own eps = EPS_FRAC * (g0 - 2 t1(2 g0)) (degrees, rounded down to a dyadic); boxes that fail are split.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math, time
from multiprocessing import Pool
from phase2_escape_cert import arb, ball, PI, DEG, PSI, geometry, Q_of, dot, u, add

EPS_FRAC = 0.5


def g_star():
    lo, hi = 29.0, 30.0
    for _ in range(80):
        m = (lo + hi) / 2
        if 4 * math.asin(math.cos(math.radians(2 * m)) / 2) - math.radians(2 * m) > 0: lo = m
        else: hi = m
    return hi


def cut_geometry(g, eps):
    G = geometry(g, g)
    t1, s, A = G["t1"], G["s"], G["A"]
    G["arcs"] = [(t1 + eps, PI / 2 - s, (arb(0), arb(0))), (PI / 2 + s, PI - t1 - eps, A)]
    G["Pe"] = u(t1 + eps); G["Pme"] = add(A, u(PI - t1 - eps))
    G["pts"] = [A, G["C1"], G["C2"], G["T1"], G["Pe"], G["T2"], G["T1m"], G["Pme"], G["T2m"]]
    return G


def h_low(G, t):
    best = arb(0)
    tm = float(t.mid()); pts = list(G["pts"])
    for lo, hi, ctr in G["arcs"]:
        lo_f, hi_f = float(lo.mid()), float(hi.mid())
        k2 = round((tm - (lo_f + hi_f) / 2) / (2 * math.pi)); tt = t - 2 * k2 * PI
        nu = min(max(tm - 2 * k2 * math.pi, lo_f + 1e-9 * (hi_f - lo_f)), hi_f - 1e-9 * (hi_f - lo_f))
        nub = arb(nu)
        if nub > lo and nub < hi: pts.append(add(ctr, u(nub)))
        if tt > lo and tt < hi:
            v = dot(ctr, u(tt)) + 1
            if v.lower() > best.lower(): best = v
    for P in pts:
        v = dot(P, u(t))
        if v.lower() > best.lower(): best = v
    return best


def F_low(G, th):
    a, b = G["a"], G["b"]
    return h_low(G, th) + G["p"] * h_low(G, th + PI + a) + G["q"] * h_low(G, th + PI - b)


def intervals(G, eps):
    A, B, C1, C2 = G["A"], G["B"], G["C1"], G["C2"]; s, t1 = G["s"], G["t1"]
    return [(-PI / 2, t1 + eps, (A, C2, C1), (G["Pe"], B, B)),
            (PI / 2 - s, PI / 2 + s, (C1, B, B), (C2, A, A)),
            (PI - t1 - eps, 3 * PI / 2, (G["Pme"], A, A), (B, C2, C1))]


def check(args, lam_depth=16):
    g0, g1, eps_d = args
    g = ball(g0, g1) * DEG; eps = arb(eps_d) * DEG
    G = cut_geometry(g, eps)
    for key in ("r1", "r2"):
        if not G[key] > 0: return False, f"{key}"
    if not (G["t1"] + eps < PI / 2 - G["s"]): return False, "cut longer than the arc"
    for xL, xR, trL, trR in intervals(G, eps):
        QL, QR = Q_of(G, *trL), Q_of(G, *trR)
        for Q, x in ((QL, xL), (QR, xR)):
            if not (dot(Q, u(x)) - 1).contains(0): return False, "identity fails"
        ln = xR - xL
        stack = [(0.0, 1.0, 0)]
        while stack:
            l0, l1, dep = stack.pop()
            lam = ball(l0, l1)
            if dot(QL, u(xL + lam * ln / 2 + PI / 2)) > 0: continue
            if dot(QR, u(xR - (1 - lam) * ln / 2 + PI / 2)) < 0: continue
            if F_low(G, xL + lam * ln) - 1 >= 0: continue
            if dep >= lam_depth: return False, f"lam [{l0:.6f},{l1:.6f}] at interval {float(xL.mid()) * 180 / math.pi:.2f}"
            m = (l0 + l1) / 2; stack += [(l0, m, dep + 1), (m, l1, dep + 1)]
    return True, ""


def eps_for(g0):
    s = math.radians(2 * g0); t1 = math.asin(math.cos(s) / 2)
    e = EPS_FRAC * (g0 - math.degrees(2 * t1))
    return math.floor(e * 2 ** 20) / 2 ** 20                     # dyadic, exact as a float and an arb


def job(box):
    out = []; todo = [box]
    while todo:
        g0, g1 = todo.pop()
        e = eps_for(g0)
        ok, info = check((g0, g1, e)) if e > 0 else (False, "eps <= 0")
        if ok: out.append((g0, g1, e, True, "")); continue
        if g1 - g0 < 1e-5: out.append((g0, g1, e, False, info)); continue
        m = (g0 + g1) / 2; todo += [(g0, m), (m, g1)]
    return out


if __name__ == "__main__":
    gs = g_star()
    G0 = float(sys.argv[1]) if len(sys.argv) > 1 else gs + 0.05
    G1 = float(sys.argv[2]) if len(sys.argv) > 2 else 30.8
    step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
    boxes = []; g = G0
    while g < G1:
        boxes.append((g, min(g + step, G1))); g += step
    t0 = time.time()
    with Pool(3) as p:
        res = [r for rs in p.map(job, boxes) for r in rs]
    bad = [r for r in res if not r[3]]
    print(f"g* = {gs:.6f} deg; range [{G0:.4f}, {G1:.4f}]; {len(res)} boxes; failures {len(bad)}; "
          f"smallest eps {min(r[2] for r in res):.5f} deg; {time.time() - t0:.0f} s")
    for r in bad[:10]: print("  FAIL", r)
    if not bad: print("CERTIFIED: the chord-cut truncated caliper escapes T(g, g) for every g in the range")
