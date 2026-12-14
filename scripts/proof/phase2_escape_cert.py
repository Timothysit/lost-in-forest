"""Interval certificate: the tilted truncated caliper Gamma_{a,b} escapes T(a, b) (upper bound of Conjecture P).

Setting (proof notes §14, phase2_geometry.py): T(a, b) of height 1, s = a + b, d = a - b; Gamma is the closed-form
tilted caliper with hull features (CCW by normal) A [-90, t1], arcB [t1, 90-s], C1 [90-s, 90+d], C2 [90+d, 90+s],
arcA [90+s, 180-t1], B [180-t1, 270]. Claim: F(th) = h(th) + p h(th+pi+a) + q h(th+pi-b) >= 1 for all th, for all
(a, b) in the parameter boxes, which cover R = {2 psi <= s <= 2 g*, |d| <= 4 t1(s) - s}.

Proof structure (h is the support function of Gamma; any point X of Gamma gives h(t) >= X.u_t, and an arc gives its
exact support on its own normal range):
  * th in [t1, 90-s]: (arcB, B, B) gives exactly 1 + 0 + 0.  th in [90+s, 180-t1]: (arcA, A, A) gives
    A.(u + p u' + q u'') + 1 = 1 by balance.  So F >= 1 there identically.
  * The three remaining intervals I = [xL, xR] have F_struct(xL) = F_struct(xR) = 1 for the structural vertex
    triples below (algebraic identities: tangency lines, the cut equation for k, and balance):
        I1 = [-90, t1]:       left (A, C2, C1)  right (A, B, B)
        I2 = [90-s, 90+s]:    left (C1, B, B)   right (C2, A, A)
        I3 = [180-t1, 270]:   left (B, A, A)    right (B, C2, C1)
    For a vertex triple F_struct(th) = Q.u_th, so F_struct(th) - 1 = Q.(u_th - u_x) = 2 sin((th-x)/2) Q.u_{(th+x)/2+90}.
    With th = xL + lam (xR - xL), lam in [0, 1]: near xL it is >= 0 iff Q_L.u_{xL + lam len/2 + 90} >= 0, near xR iff
    Q_R.u_{xR - (1-lam) len/2 + 90} <= 0.  Elsewhere a generic lower bound (max over curve points and valid arcs per
    slot) must give F >= 1.
  * Every (box, lam-interval) must pass one of the three tests; failures are split (lam first, then the box).
Also certified per box: the segment lengths r1, r2 > 0 (c >= 0 is a hand lemma) (so Gamma is the convex chain described, and its length is
the closed form L(s)), and the identities Q.u_x = 1 hold as balls containing 1 (sanity; they are proved by hand).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import math, time
from multiprocessing import Pool
from flint import arb, ctx

ctx.prec = 100
PI = arb.pi(); DEG = PI / 180
PHI = (arb(1) / 6 + arb(4) / 3 * ((arb(17) / 64).asin() / 3).sin()).asin()
PSI = (arb(1) / (2 * PHI.cos())).atan()


def u(t): return (t.cos(), t.sin())
def dot(P, Q): return P[0] * Q[0] + P[1] * Q[1]
def add(P, Q): return (P[0] + Q[0], P[1] + Q[1])
def sc(c, P): return (c * P[0], c * P[1])
def rot(P, t):                      # R_t P
    c, s = t.cos(), t.sin(); return (c * P[0] - s * P[1], s * P[0] + c * P[1])


def ball(lo, hi):
    a, b = arb(lo), arb(hi); bl = a.union(b); assert bl.contains(a) and bl.contains(b); return bl


def t1_of(s): return (s.cos() / 2).asin()


def geometry(a, b):
    s, d = a + b, a - b
    t1 = t1_of(s); aa = 1 / t1.cos()
    A, B = (aa, arb(0)), (arb(0), arb(0))
    k = a.cos() * (2 * b.cos() + aa * b.sin()) - 1
    nC = u(PI / 2 + d); n1 = u(PI / 2 - s); n2 = u(PI / 2 + s); h2 = 1 + dot(A, n2)
    def meet(m1, g1, m2, g2):
        det = m1[0] * m2[1] - m1[1] * m2[0]
        return ((g1 * m2[1] - g2 * m1[1]) / det, (m1[0] * g2 - m2[0] * g1) / det)
    C1 = meet(n1, arb(1), nC, k); C2 = meet(n2, h2, nC, k)
    G = dict(a=a, b=b, s=s, d=d, t1=t1, A=A, B=B, C1=C1, C2=C2, k=k,
             T1=u(t1), T2=u(PI / 2 - s), T1m=add(A, u(PI - t1)), T2m=add(A, u(PI / 2 + s)),
             p=b.sin() / s.sin(), q=a.sin() / s.sin())
    # segment lengths (closed forms, proof notes): r1 = |T2 C1|, r2 = |C2 T2'|, c = |C1 C2|
    G["r1"] = (k - (2 * a).cos()) / (2 * a).sin()
    G["r2"] = (k + aa * d.sin() - (2 * b).cos()) / (2 * b).sin()
    G["c"] = (1 - k * (2 * a).cos()) / (2 * a).sin() + (h2 - k * (2 * b).cos()) / (2 * b).sin()
    return G


def Q_of(G, V1, V2, V3):
    """F_struct(th) = Q.u_th for the vertex triple (slot1, slot2, slot3)."""
    a, b = G["a"], G["b"]
    return add(add(V1, sc(G["p"], rot(V2, -(PI + a)))), sc(G["q"], rot(V3, -(PI - b))))


def h_low(G, t):
    """Rigorous lower bound for h over the angle ball t: max over curve points and valid arcs."""
    best = arb(0)                                   # B = origin is on Gamma: h >= 0
    tm = float(t.mid())
    pts = [G["A"], G["C1"], G["C2"], G["T1"], G["T2"], G["T1m"], G["T2m"]]
    for lo, hi, ctr in [(G["t1"], PI / 2 - G["s"], (arb(0), arb(0))), (PI / 2 + G["s"], PI - G["t1"], G["A"])]:
        lo_f, hi_f = float(lo.mid()), float(hi.mid())
        k2 = round((tm - (lo_f + hi_f) / 2) / (2 * math.pi)); tt = t - 2 * k2 * PI
        nu = min(max(tm - 2 * k2 * math.pi, lo_f + 1e-9 * (hi_f - lo_f)), hi_f - 1e-9 * (hi_f - lo_f))
        nub = arb(nu)
        if nub > lo and nub < hi:
            pts.append(add(ctr, u(nub)))
        if tt > lo and tt < hi:                     # whole ball inside the arc's normal range: exact support
            v = dot(ctr, u(tt)) + 1
            best = v if v.lower() > best.lower() else best
    for P in pts:
        v = dot(P, u(t))
        if v.lower() > best.lower(): best = v
    return best


def F_low(G, th):
    a, b = G["a"], G["b"]
    return h_low(G, th) + G["p"] * h_low(G, th + PI + a) + G["q"] * h_low(G, th + PI - b)


def intervals(G):
    A, B, C1, C2 = G["A"], G["B"], G["C1"], G["C2"]; s, t1 = G["s"], G["t1"]
    return [(-PI / 2, t1, (A, C2, C1), (A, B, B)),
            (PI / 2 - s, PI / 2 + s, (C1, B, B), (C2, A, A)),
            (PI - t1, 3 * PI / 2, (B, A, A), (B, C2, C1))]


ETA = arb(0)          # negative control: set ETA > 0 (claim F >= 1 + ETA, false near the zeros) and expect failure


def check_box(box, lam_depth=14):
    """box = (s0, s1, d0, d1) in degrees. Returns (ok, info)."""
    s0, s1, d0, d1 = box
    s = ball(s0, s1) * DEG; d = ball(d0, d1) * DEG
    a, b = (s + d) / 2, (s - d) / 2
    G = geometry(a, b)
    # c >= 0 is proved by hand (proof notes §15: c >= 0 <=> tan(s/2) >= 1/(2 cos t1), true for s >= 2 psi);
    # r1, r2 > 0 are certified here.
    for key in ("r1", "r2"):
        if not G[key] > 0: return False, f"{key} not > 0: {G[key]}"
    for xL, xR, trL, trR in intervals(G):
        QL, QR = Q_of(G, *trL), Q_of(G, *trR)
        for Q, x in ((QL, xL), (QR, xR)):
            if not (dot(Q, u(x)) - 1).contains(0): return False, "identity Q.u_x = 1 fails"
        ln = xR - xL
        stack = [(0.0, 1.0, 0)]
        while stack:
            l0, l1, dep = stack.pop()
            lam = ball(l0, l1)
            # F_struct - 1 - ETA = 2 sin(.)Q.u(.) - ETA; with ETA = 0 only the sign of Q.u matters
            SL = (lam * ln / 2).sin(); SR = ((1 - lam) * ln / 2).sin()
            if ETA == 0:
                if dot(QL, u(xL + lam * ln / 2 + PI / 2)) > 0: continue
                if dot(QR, u(xR - (1 - lam) * ln / 2 + PI / 2)) < 0: continue
            else:
                if 2 * SL * dot(QL, u(xL + lam * ln / 2 + PI / 2)) - ETA >= 0: continue
                if -2 * SR * dot(QR, u(xR - (1 - lam) * ln / 2 + PI / 2)) - ETA >= 0: continue
            th = xL + lam * ln
            if F_low(G, th) - 1 - ETA >= 0: continue
            if dep >= lam_depth: return False, f"lam [{l0:.6f},{l1:.6f}] interval {float(xL.mid())/math.pi*180:.1f}"
            m = (l0 + l1) / 2; stack += [(l0, m, dep + 1), (m, l1, dep + 1)]
    return True, ""


def in_region(box, pad=1e-6):
    s0, s1, d0, d1 = box
    sp = math.radians(s0)
    t1 = math.asin(math.cos(sp) / 2)
    dmax = math.degrees(4 * t1) - s0                 # max over the box of 4 t1(s) - s (decreasing in s)
    psi2 = 2 * math.degrees(float(PSI.mid()))
    return s1 >= psi2 - pad and min(abs(d0), abs(d1)) * (d0 * d1 > 0) <= dmax + pad


def job(box):
    out = []; todo = [box]
    while todo:
        bx = todo.pop()
        if not in_region(bx): continue
        ok, info = check_box(bx)
        if ok: out.append((bx, True, "")); continue
        s0, s1, d0, d1 = bx
        if s1 - s0 < 1e-3: out.append((bx, False, info)); continue
        sm, dm = (s0 + s1) / 2, (d0 + d1) / 2
        todo += [(s0, sm, d0, dm), (sm, s1, d0, dm), (s0, sm, dm, d1), (sm, s1, dm, d1)]
    return out


if __name__ == "__main__":
    if len(sys.argv) > 3:
        ETA = arb(sys.argv[3])
    S0 = 2 * float(PSI.mid()) * 180 / math.pi - 1e-6
    S1 = 59.2493                                     # 2 g* = 59.24913...: 4 t1(s) = s
    ds = float(sys.argv[1]) if len(sys.argv) > 1 else 0.25
    dd = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    boxes = []
    s = S0
    while s < S1:
        d = -12.0
        while d < 12.0:
            bx = (s, min(s + ds, S1), d, d + dd)
            if in_region(bx): boxes.append(bx)
            d += dd
        s += ds
    t = time.time()
    with Pool(4) as p:
        res = [r for rs in p.map(job, boxes) for r in rs]
    bad = [r for r in res if not r[1]]
    print(f"{len(boxes)} initial boxes -> {len(res)} final boxes; failures {len(bad)}; {time.time()-t:.0f} s")
    for r in bad[:10]: print("  FAIL", r)
    if not bad: print("CERTIFIED: the tilted truncated caliper escapes T(a, b) on all boxes covering the region")
