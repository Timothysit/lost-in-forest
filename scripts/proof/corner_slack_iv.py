"""Interval-arithmetic certificate for Lemma C4 (Proposition C, corner sharpness). Rigorous version of
corner_slack_cert.py.

Claim: for all (alpha, beta) with alpha, beta in [2psi - 2phi, 2phi] and alpha + beta >= 2psi, and all t with
|t + 90deg| >= psi (mod 360) such that one of t, t+pi+alpha, t+pi-beta lies in
Z0 = [90deg - 2psi + 4.5deg, 90deg + 2psi - 4.5deg] (mod 360), the Zalgaller constraint
F(t) = h(t) + p h(t+pi+alpha) + q h(t+pi-beta) satisfies F(t) >= 1 + ETA0, with ETA0 = 0.02.

Method (python-flint arb ball arithmetic, 80-bit):
  * phi, psi, the curve points and p, q are arb enclosures.
  * The parameter space is covered by boxes A x B (padded beyond the region) and the circle by t-intervals T.
    On a box, every angle is an arb ball containing the whole range.
  * h is bounded below by the max over pieces of a rigorous lower bound of that piece on the angle ball:
    - points P of the curve: |P| cos(theta - arg P), using A, B, C, the four arc endpoints, and the two arc points
      whose normals are nearest the ball's midpoint (any point of the curve gives a valid lower bound);
    - the arcs: if the whole ball lies in an arc's normal range, the arc's exact support (1, or A.u + 1).
  * h >= 0 because B = 0 is on the curve, so p*h >= lower(p)*lower(h).
  * A box is skipped only if, by float tests padded outward, no point of it satisfies the hypothesis.
    Otherwise it must have lower(F) >= 1 + ETA0; if not, it is split in t (and in the parameters when the t-width
    is already small) and re-checked.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, math, time
from multiprocessing import Pool
from flint import arb, ctx

ctx.prec = 80
PI = arb.pi()
PHI = (arb(1) / 6 + arb(4) / 3 * ((arb(17) / 64).asin() / 3).sin()).asin()
PSI = (arb(1) / (2 * PHI.cos())).atan()
DEG = PI / 180
A = (1 / PHI.cos(), arb(0)); B = (arb(0), arb(0)); C = (PSI.tan(), arb(1))
def u(th): return (th.cos(), th.sin())
def add(P, Q): return (P[0] + Q[0], P[1] + Q[1])
ENDS = [u(PHI), u(PI / 2 - 2 * PSI), add(A, u(PI / 2 + 2 * PSI)), add(A, u(PI - PHI))]
BARC = (PHI, PI / 2 - 2 * PSI)            # B-arc normal range (unit circle about B)
AARC = (PI / 2 + 2 * PSI, PI - PHI)       # A-arc normal range (unit circle about A)
ETA0 = arb(sys.argv[3]) if len(sys.argv) > 3 else arb("0.02")

# float versions for the (conservative, padded) hypothesis test and box layout
f = lambda x: float(x.mid())
phi_f, psi_f, pi = f(PHI), f(PSI), math.pi
Z0_f = (pi / 2 - 2 * psi_f + 4.5 * pi / 180, pi / 2 + 2 * psi_f - 4.5 * pi / 180)
PAD = 1e-9


def polar(P):
    r = (P[0] ** 2 + P[1] ** 2).sqrt()
    return r, arb.atan2(P[1], P[0])
POINTS = [polar(P) for P in [A, C] + ENDS]          # B = origin contributes 0 (the default)


def ball(lo, hi):
    """Smallest arb ball containing the float interval [lo, hi] (floats are exact dyadics; no float rounding)."""
    a, b = arb(lo), arb(hi)
    bl = a.union(b)
    assert bl.contains(a) and bl.contains(b)
    return bl


def lower(x):
    return x.lower()


def h_low(th, th_lo, th_hi):
    """Rigorous lower bound of h over the angle interval [th_lo, th_hi] (floats), with th the arb ball containing
    it. Returns an arb whose lower endpoint is a valid lower bound."""
    best = arb(0)                        # B gives 0
    cands = []
    for r, ang in POINTS:
        if r.contains(0):
            continue
        cands.append(r * (th - ang).cos())
    # nearest arc points to the midpoint (valid curve points for any angle)
    mid = (th_lo + th_hi) / 2
    k = math.floor((mid - phi_f) / (2 * pi))             # shift so the midpoint is in [phi, phi + 2pi)
    m0 = mid - 2 * pi * k
    # clamp strictly inside the arcs' normal ranges, so u(nu_b) and A + u(nu_a) are points of the arcs themselves
    nu_b = min(max(m0, f(BARC[0]) + PAD), f(BARC[1]) - PAD)
    nu_a = min(max(m0, f(AARC[0]) + PAD), f(AARC[1]) - PAD)
    cands.append((th - arb(nu_b)).cos())                                  # point u(nu_b) of the B-arc
    PA = add(A, u(arb(nu_a)))
    ra, aa = polar(PA)
    cands.append(ra * (th - aa).cos())
    # whole-arc support if the interval lies inside an arc's normal range (after the same shift)
    lo_s, hi_s = th_lo - 2 * pi * k, th_hi - 2 * pi * k
    if lo_s >= f(BARC[0]) + PAD and hi_s <= f(BARC[1]) - PAD:
        cands.append(arb(1))
    if lo_s >= f(AARC[0]) + PAD and hi_s <= f(AARC[1]) - PAD:
        cands.append(A[0] * (th - 2 * PI * k).cos() + A[1] * (th - 2 * PI * k).sin() + 1)
    lows = [c.lower() for c in cands]
    return max(lows + [arb(0).lower()])


def mod2pi_intersects(lo, hi, zlo, zhi):
    if hi - lo >= 2 * pi:
        return True
    k = math.floor((lo - zlo) / (2 * pi))
    for s in (k - 1, k, k + 1):
        a, b = lo - 2 * pi * s, hi - 2 * pi * s
        if b >= zlo - PAD and a <= zhi + PAD:
            return True
    return False


def needs_check(t0, t1, a0, a1, b0, b1):
    # some t in the cell with |t + 90deg| >= psi (mod 2pi)?
    c = -pi / 2
    def dist_to_c(x):
        return abs((x - c + pi) % (2 * pi) - pi)
    near_all = (t1 - t0) < psi_f and dist_to_c(t0) < psi_f - PAD and dist_to_c(t1) < psi_f - PAD \
        and dist_to_c((t0 + t1) / 2) < psi_f - PAD
    if near_all:
        return False
    return (mod2pi_intersects(t0, t1, *Z0_f) or mod2pi_intersects(t0 + pi + a0, t1 + pi + a1, *Z0_f)
            or mod2pi_intersects(t0 + pi - b1, t1 + pi - b0, *Z0_f))


def F_low(t0, t1, a0, a1, b0, b1):
    T, Aa, Bb = ball(t0, t1), ball(a0, a1), ball(b0, b1)
    p = Bb.sin() / (Aa + Bb).sin(); q = Aa.sin() / (Aa + Bb).sin()
    h0 = h_low(T, t0, t1)
    h1 = h_low(T + PI + Aa, t0 + pi + a0, t1 + pi + a1)
    h2 = h_low(T + PI - Bb, t0 + pi - b1, t1 + pi - b0)
    return arb(h0) + p.lower() * arb(h1) + q.lower() * arb(h2)    # each term a valid lower bound


def certify_box(args):
    a0, a1, b0, b1, dt = args
    stack = []
    nt = int(math.ceil(2 * pi / dt))
    for i in range(nt):
        stack.append((-pi + i * dt, min(-pi + (i + 1) * dt, pi), a0, a1, b0, b1, 0))
    checked = 0; worst = None; fails = []
    while stack:
        t0, t1, x0, x1, y0, y1, depth = stack.pop()
        if not needs_check(t0, t1, x0, x1, y0, y1):
            continue
        val = F_low(t0, t1, x0, x1, y0, y1)
        checked += 1
        margin = float((val - 1 - ETA0).lower())          # for reporting only
        if val > 1 + ETA0:                                 # arb strict predicate: certainly greater
            worst = margin if worst is None else min(worst, margin)
            continue
        if depth >= 12:
            fails.append((t0, t1, x0, x1, y0, y1, margin)); continue
        if (t1 - t0) > 4 * max(x1 - x0, y1 - y0):
            tm = (t0 + t1) / 2
            stack += [(t0, tm, x0, x1, y0, y1, depth + 1), (tm, t1, x0, x1, y0, y1, depth + 1)]
        else:
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for xx in ((x0, xm), (xm, x1)):
                for yy in ((y0, ym), (ym, y1)):
                    stack.append((t0, t1, xx[0], xx[1], yy[0], yy[1], depth + 1))
    return checked, worst, fails


if __name__ == "__main__":
    t_start = time.time()
    lo = f(2 * PSI - 2 * PHI) - 1e-6; hi = f(2 * PHI) + 1e-6
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 0.01
    dt = float(sys.argv[2]) if len(sys.argv) > 2 else 0.004
    n = int(math.ceil((hi - lo) / step))
    edges = [lo + i * (hi - lo) / n for i in range(n + 1)]
    boxes = [(edges[i], edges[i + 1], edges[j], edges[j + 1], dt) for i in range(n) for j in range(n)
             if edges[i + 1] + edges[j + 1] >= f(2 * PSI) - 1e-6]
    print(f"phi in {PHI}, psi in {PSI}; {len(boxes)} parameter boxes, t-step {dt}", flush=True)
    with Pool(16) as pool:
        res = pool.map(certify_box, boxes)
    checked = sum(r[0] for r in res); fails = [x for r in res for x in r[2]]
    worst = min(r[1] for r in res if r[1] is not None)
    print(f"checked {checked} boxes in {time.time() - t_start:.0f}s; worst certified margin over 1 + ETA0: {worst:.3e}")
    print("LEMMA C4 (interval arithmetic):", "CERTIFIED" if not fails else f"FAILED on {len(fails)} boxes", flush=True)
    for x in fails[:5]:
        print("  fail", x)
