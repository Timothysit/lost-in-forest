"""Interval-arithmetic certificate for the non-low ledger bound of Conjecture T (proof §13, step (1b)).

Claim, for a trapezoid K (base b, top l, top-left x1; width 1) in the given T1 frame (policy a, optional mirror):
for every walk position theta in (0, 2 pi) and every switching set W of arc sources,
    |R(theta) + sum_{s in W} delta_s(theta)| <= 1,
where R is the strip-only ledger state and delta_s the change when source s switches from the strip to the leg
triangle T1 (notation of lemma_d_check.py). The walk is split into zones (rel coordinates):
  OFF  [0, 2psi] and [2pi-2psi, 2pi]: |R| = MU/2 < 1; prefix (Phi) form of Lemma D with cell bounds.
  TR1  [2psi, pi/2-phi], TR2 [3pi/2+phi, 2pi-2psi]: perturbation from the circle point at the zone's end
       (Lemma P below), using the circle-side constant gamma of Lemma D's pointwise form.
  CIRC [pi/2-phi, 3pi/2+phi]: |R| = 1 exactly (identity 2 sin phi = cos 2psi, equivalent to Zalgaller's cubic);
       pointwise form N(mu) <= rho mu of Lemma D. Sources within ETA of the tangency point are bounded in closed
       form, N_win(mu) <= kappa min(arcsin mu, ETA), using R = u(t* + pi/2) exactly; all other sources by cells.
Lemma P (TR1; TR2 is symmetric). Let theta = theta_e - Delta, R_e = R(theta_e), and suppose at theta_e every switch
points inward with N_e(mu) <= gamma mu (gamma < 1). Only the strip antipodes of arc 2 change status in the zone,
so R(theta) + sum_W delta_s(theta) = V_W + e with V_W = R_e + sum_W delta_s(theta_e) and e = int over D \\ W of
u(t + pi), D = (t_theta, t_e]. Then |V_W|^2 <= 1 - (1/gamma - 1) S^2 (S = sum_W |delta_s(theta_e)|),
R_e.e <= -k |D\\W| with k = min_D (-R_e.u(t+pi)), |e| <= |D\\W|, |V_W - R_e| <= S, hence
|V_W + e|^2 <= 1 + Delta'^2/(1 - gamma) - 2 k Delta' <= 1 whenever Delta' <= 2 k (1 - gamma).

Rigour: python-flint arb balls (100 bits) for all constants, source cells and position cells; a cell's sources may
take several status patterns, each counted with its own bound (over-counting is safe). Output: PASS/FAIL per
trapezoid with the worst margins.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import math, itertools
from multiprocessing import Pool
from flint import arb, ctx

ctx.prec = 100
PI = arb.pi()
PHI = (arb(1) / 6 + arb(4) / 3 * ((arb(17) / 64).asin() / 3).sin()).asin()
PSI = (arb(1) / (2 * PHI.cos())).atan()
MU = 2 * (2 * PSI).sin()
ETA = arb("0.05")
ARCS = [(PHI, PI / 2 - 2 * PSI), (PI / 2 + 2 * PSI, PI - PHI)]
f = lambda x: float(x.mid())
TIE = 1e-25


def U(x): return (x.cos(), x.sin())
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def ball(lo, hi): return arb(lo).union(arb(hi))
def up(x):   # float upper bound, rounded outward (float() of an arb endpoint rounds to nearest)
    v = float(x.upper()); assert v == v, "NaN bound"; return math.nextafter(v, math.inf)
def lo(x):   # float lower bound, rounded outward
    v = float(x.lower()); assert v == v, "NaN bound"; return math.nextafter(v, -math.inf)


assert abs(2 * PHI.sin() - (2 * PSI).cos()) < arb("1e-25")          # the identity behind |R| = 1 on CIRC

# zones (rel coordinates): name, lo, hi
Z = [("OFFa", arb(0), 2 * PSI), ("TR1", 2 * PSI, PI / 2 - PHI), ("G1", PI / 2 - PHI, PI / 2 + PHI),
     ("P1", PI / 2 + PHI, PI - 2 * PSI), ("G2", PI - 2 * PSI, PI), ("G3", PI, PI + 2 * PSI),
     ("P2", PI + 2 * PSI, 3 * PI / 2 - PHI), ("G4", 3 * PI / 2 - PHI, 3 * PI / 2 + PHI),
     ("TR2", 3 * PI / 2 + PHI, 2 * PI - 2 * PSI), ("OFFb", 2 * PI - 2 * PSI, 2 * PI)]


class Trap:
    def __init__(self, b, l, x1, mirror, xr=None, bml=None):
        """Parameters may be arb balls (boxes). xr = b - x1 - l and bml = b - l can be passed directly to keep a box
        tight. All T1 weights are written in closed forms without cancellation:
        cot a1 = x1, cot b1 = xr, 1/H1 = (b - l)/b, p1/H1 = sqrt(1 + x1^2)/b, q1/H1 = sqrt(1 + xr^2)/b, kappa = l/b."""
        b, l, x1 = arb(b), arb(l), arb(x1)
        xr = b - x1 - l if xr is None else arb(xr)
        bml = b - l if bml is None else arb(bml)
        if mirror:
            x1, xr = xr, x1
        a1, b1 = arb.atan2(arb(1), x1), arb.atan2(arb(1), xr)
        self.a1, self.b1 = a1, b1
        self.H1 = b / bml
        wa, wb = (1 + x1 * x1).sqrt() / b, (1 + xr * xr).sqrt() / b       # p1 / H1 and q1 / H1
        # offsets o with (T1 weight, strip weight); delta = sum over remaining offsets of (wT - wS) u(t + o)
        self.offs = [(arb(0), bml / b, arb(1)), (PI, arb(0), arb(1)),
                     (PI + a1, wa, arb(0)), (PI - b1, wb, arb(0))]
        self.kappa = l / b


def rel(xa, xb):
    """rel coordinates (x + pi/2) mod 2pi of the direction interval [xa, xb] (precise endpoint balls), as a list of
    endpoint pairs (two pieces if the interval straddles the walk's start)."""
    ya, yb = xa + PI / 2, xb + PI / 2
    k = math.floor((f(ya) + f(yb)) / 2 / (2 * f(PI)))
    ya, yb = ya - 2 * PI * k, yb - 2 * PI * k
    if lo(ya) < -TIE:
        return [(ya + 2 * PI, 2 * PI), (arb(0), yb)]
    if up(yb - 2 * PI) > TIE:
        return [(ya, 2 * PI), (arb(0), yb - 2 * PI)]
    return [(ya, yb)]


def status(xa, xb, th):
    """'R' (remaining for every theta in th), 'P' (passed), or '?' for the direction ball x.
    A difference below TIE is a tie between the same closed-form number (zone boundaries are exactly the rel values
    of arc endpoints, and source cells end exactly at arc endpoints); a tie affects only a null set of sources."""
    out = set()
    ta, tb = th
    for ya, yb in rel(xa, xb):
        if lo(ya - tb) > -TIE:
            out.add("R")
        elif up(yb - ta) < TIE:
            out.add("P")
        else:
            out.add("?")
    return "?" if len(out) > 1 or "?" in out else out.pop()


def state(th, zone_mid):
    """Strip-only ledger state R(theta) for theta in the ball th (cells never straddle a strip event)."""
    R = [arb(0), -MU / 2]
    if zone_mid < f(PI):
        R[1] += MU
    for (a, b) in ARCS:
        for o in (arb(0), PI):
            c = o + PI / 2
            k = math.floor(f(a + c) / (2 * f(PI)))
            c = c - 2 * PI * k                                         # rel(t + o) = t + c on this arc
            if zone_mid < f(a + c):
                t0 = a
            elif zone_mid > f(b + c):
                t0 = b
            else:
                t0 = th - c
            R[0] += (b + o).sin() - (t0 + o).sin()
            R[1] += (t0 + o).cos() - (b + o).cos()
    return R


def source_cells(K):
    cells = []
    for (a, b) in ARCS:
        for i in range(K):
            cells.append((a + (b - a) * i / K, a + (b - a) * (i + 1) / K))
    return cells


def clip(cells, wl, wr):
    """Parts of the cells outside the window [wl, wr] (balls); unclear overlaps keep the whole cell."""
    out = []
    for (a, b) in cells:
        if b.upper() < wl.lower() or a.lower() > wr.upper():
            out.append((a, b))
            continue
        if lo(a - wl) >= 0 and up(b - wr) <= 0:              # certainly inside the window
            continue
        if up(wl - a) > 0:                                   # keep any possible piece outside (conservative)
            out.append((a, wl))
        if up(b - wr) > 0:
            out.append((wr, b))
    return out


def events(T, th, R, cells):
    """For each (cell, admissible status pattern) with delta != 0: (lower bound of c, upper bound of n * mass)."""
    rho = (R[0] * R[0] + R[1] * R[1]).sqrt()
    ev = []
    for (a, b) in cells:
        cell = ball(a, b) if a.upper() < b.lower() else a.union(b)
        mass = up(b - a)
        if mass <= 0:
            continue
        st = [status(a + o, b + o, th[:2]) for o, _, _ in T.offs]
        choices = [("R", "P") if s == "?" else (s,) for s in st]
        for pat in itertools.product(*choices):
            if all(p == "R" for p in pat) or all(p == "P" for p in pat):
                continue                                               # delta = 0 by the balance identities
            # delta = sum over remaining offsets = -(sum over passed offsets), by the exact balance identities
            # (the full sum vanishes for every true parameter value); use the shorter sum to avoid cancellation
            C = [arb(0), arb(0)]
            use = "R" if sum(p == "R" for p in pat) <= sum(p == "P" for p in pat) else "P"
            sg = 1 if use == "R" else -1
            for (o, wT, wS), p in zip(T.offs, pat):
                if p == use:
                    C[0] += sg * (wT - wS) * o.cos(); C[1] += sg * (wT - wS) * o.sin()
            n = (C[0] * C[0] + C[1] * C[1]).sqrt()
            if n.upper() < 1e-12:
                ev.append((-1.0, math.nextafter(mass * up(n), math.inf) + 1e-300)); continue
            g = arb.atan2(C[1], C[0])
            c = -dot(R, U(cell + g)) / rho
            ev.append((lo(c), math.nextafter(mass * up(n), math.inf)))   # outward after the float product
    return ev


def window(T, zone, th):
    """Window (wl, wr, kappa) for CIRC subzones with tangency, with a check of the window sources' pattern."""
    if zone == "P1":
        wr = th[1] - PI / 2; wl = wr - ETA; need = {1: "R", 2: "R", 3: "R"}; arc = 0
    elif zone == "G2":
        wr = ARCS[0][1]; wl = wr - ETA; need = {0: "P", 1: "R", 2: "R", 3: "R"}; arc = 0
    elif zone == "G3":
        wl = ARCS[1][0]; wr = wl + ETA; need = {0: "R", 1: "P", 2: "P", 3: "P"}; arc = 1
    elif zone == "P2":
        wl = th[0] - PI / 2; wr = wl + ETA; need = {1: "P", 2: "P", 3: "P"}; arc = 1
    else:
        return None
    A, B = ARCS[arc]
    wl = A if wl.lower() < f(A) else wl
    wr = B if wr.upper() > f(B) else wr
    # widen by TIE on both sides so that tie slivers next to the window are covered by the window bound (its sources
    # are then within ETA + 2 TIE of the tangency point; outside the arcs there are no sources)
    wl, wr = wl - arb(TIE), wr + arb(TIE)
    cl = A if lo(wl - A) < 0 else wl                         # pattern check on the part inside the arc
    cr = B if up(wr - B) > 0 else wr
    for i, s in need.items():
        if status(cl + T.offs[i][0], cr + T.offs[i][0], th[:2]) != s:
            return "bad"
    return wl, wr, T.kappa


OMEGA = {"G1": lambda th: PHI + PI / 2, "P1": lambda th: th, "G2": lambda th: PI - 2 * PSI,
         "G3": lambda th: PI + 2 * PSI, "P2": lambda th: th, "G4": lambda th: 3 * PI / 2 - PHI}


def circ_cell(T, zone, th, cells, mid):
    # on CIRC the state is exactly the unit vector u(omega(theta)) (identity 2 sin phi = cos 2 psi); check it at the
    # cell's ends and use the closed form
    for x in (th[0], th[1], arb(mid)):
        Rm, om = state(arb(x), mid), OMEGA[zone](arb(x))
        assert abs(Rm[0] - om.cos()) < arb("1e-20") and abs(Rm[1] - om.sin()) < arb("1e-20"), (zone, x)
    R = U(OMEGA[zone](th[2]))
    rho = arb(1)
    w = window(T, zone, th)
    if w == "bad":
        return False, math.inf, None, "window pattern"
    if w is not None:
        wl, wr, kap = w
        cells = clip(cells, wl, wr)
    ev = sorted(events(T, th, R, cells))
    rl = arb(1)
    if ev and ev[0][0] <= 0:
        return False, math.inf, None, f"switch with c <= 0 (c >= {ev[0][0]:.3g})"
    ETAW = ETA + 2 * arb(TIE)                                  # window length bound after widening
    if w is not None and not (rl * ETAW.cos() > kap):
        return False, math.inf, None, "monotonicity"
    Ck, worst, gam = arb(0), -1.0, 0.0
    for c, nu in ev:
        Ck += arb(nu)
        cb = arb(c)
        lhs = Ck + (kap * (cb.asin() if c < f(ETAW.sin()) else ETAW) if w is not None else 0)
        rhs = rl * cb
        worst = max(worst, up(lhs - rhs))
        gam = max(gam, up(lhs / cb))
    if w is not None:
        gam = max(gam, up(kap * ETAW / ETAW.sin()))
    return worst < 0, worst, gam, ""


def phi_cell(T, th, cells, mid):
    R = state(th[2], mid)
    rho = (R[0] * R[0] + R[1] * R[1]).sqrt()
    assert lo(rho) > 0
    ev = sorted(events(T, th, R, cells))
    X, L, worst = arb(0), arb(0), -1.0
    for r in (arb(rho.lower()), arb(rho.upper())):
        worst = max(worst, up(r * r - 1))
    for c, nu in ev:
        X += arb(nu); L += arb(c) * arb(nu)
        for r in (arb(rho.lower()), arb(rho.upper())):
            worst = max(worst, up(r * r + X * X - 2 * r * L - 1))
    return worst < 0, worst, None, ""


def zone_cells(name, h, D=None):
    _, a, b = [z for z in Z if z[0] == name][0]
    if D is not None:                  # the part of a transition zone not covered by Lemma P
        a, b = (a, b - D) if name == "TR1" else (a + D, b)
    n = max(1, math.ceil((f(b) - f(a)) / h))
    for i in range(n):
        ta, tb = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        yield (ta, tb, ta.union(tb)), (f(ta) + f(tb)) / 2


def run(job):
    params, zone, idx, h, K = job[:5]
    T = Trap(*params)
    th, mid = list(zone_cells(zone, h, *job[5:]))[idx]
    cells = source_cells(K)
    if zone.startswith("OFF") or zone.startswith("TR"):
        return (job,) + phi_cell(T, th, cells, mid)
    return (job,) + circ_cell(T, zone, th, cells, mid)


def tr_check(args, gam_e, zone):
    """Lemma P for a whole transition zone, with gamma from the adjacent circle cell."""
    T = Trap(*args)
    if zone == "TR1":
        A, B = ARCS[1]; Re = U(PHI + PI / 2); sgn = -1; zlo, zhi = 2 * PSI, PI / 2 - PHI
    else:
        A, B = ARCS[0]; Re = U(3 * PI / 2 - PHI); sgn = +1; zlo, zhi = 3 * PI / 2 + PHI, 2 * PI - 2 * PSI
    # only the strip antipodes of the arc change status in the zone: every other direction family avoids it
    for k, (a, bb) in enumerate(ARCS):
        for i, (o, _, _) in enumerate(T.offs):
            if (k, i) == ((1 if zone == "TR1" else 0), 1):
                continue
            for j in range(64):
                pa, pb = a + (bb - a) * j / 64 + o, a + (bb - a) * (j + 1) / 64 + o
                for ya, yb in rel(pa, pb):
                    if not (up(yb - zlo) < TIE or lo(ya - zhi) > -TIE):
                        return False, f"direction family ({k},{i}) meets the zone", None
    def kmin(D):                       # min of sgn * R_e.u(t + pi) over the D-range of sources next to the end
        k = None
        P = (B - D, B) if zone == "TR1" else (A, A + D)
        for j in range(256):
            piece = (P[0] + (P[1] - P[0]) * j / 256).union(P[0] + (P[1] - P[0]) * (j + 1) / 256)
            v = sgn * dot(Re, U(piece + PI))
            k = lo(v) if k is None else min(k, lo(v))
        return arb(k)
    width = zhi - zlo
    D = width
    for _ in range(40):                # largest D (<= width) with D <= 2 k(D) (1 - gamma), by bisection-like descent
        if (2 * kmin(D) * (1 - arb(gam_e)) - D).lower() > 0:
            break
        D = D * arb("0.97")
    else:
        return False, -1.0, None
    return True, float((2 * kmin(D) * (1 - arb(gam_e)) - D).lower()), D


if __name__ == "__main__":
    import time, warnings; warnings.filterwarnings("ignore")
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.004
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    lines = open("results/logs/lemma_d_check.log").read().splitlines()
    traps = []
    for s in lines:
        if "PASS" in s:
            kv = dict(x.split("=") for x in s.split()[:3])
            traps.append((kv["b"], kv["l"], kv["x1"], "mirror True" in s))
    only = sys.argv[3] if len(sys.argv) > 3 else None
    if only:
        traps = [t for t in traps if f"{t[0]},{t[1]},{t[2]}" == only]
    t0 = time.time()
    zones = ["OFFa", "G1", "P1", "G2", "G3", "P2", "G4", "OFFb"]
    jobs = [(tr, z, i, h, K) for tr in traps for z in zones for i in range(len(list(zone_cells(z, h))))]
    with Pool(4) as pool:
        res = pool.map(run, jobs, chunksize=8)
    allpass = 0
    for tr in traps:
        rs = [r for r in res if r[0][0] == tr]
        fails = [r for r in rs if not r[1]]
        worst = {z: max(r[2] for r in rs if r[0][1] == z) for z in zones}
        g1 = [r for r in rs if r[0][1] == "G1" and r[0][2] == 0][0][3]
        g4 = [r for r in rs if r[0][1] == "G4" and r[0][2] == max(x[0][2] for x in rs if x[0][1] == "G4")][0][3]
        tr1 = tr_check(tr, g1, "TR1"); tr2 = tr_check(tr, g4, "TR2")
        rest = []
        for zn, t in (("TR1", tr1), ("TR2", tr2)):
            if t[0] and f(t[2]) < f(PI / 2 - PHI - 2 * PSI) - 1e-12:
                n = len(list(zone_cells(zn, h, t[2])))
                rest += [run((tr, zn, i, h, K, t[2])) for i in range(n)]
        fails += [r for r in rest if not r[1]]
        worst["TRrest"] = max([r[2] for r in rest], default=-1.0)
        ok = not fails and tr1[0] and tr2[0]
        allpass += ok
        print(f"b={tr[0]} l={tr[1]} x1={tr[2]} mirror={tr[3]}: {'PASS' if ok else 'FAIL'}  "
              f"cells {len(rs)} (failed {len(fails)}); worst margin OFF {max(worst['OFFa'], worst['OFFb']):+.3e} "
              f"CIRC {max(worst[z] for z in zones[1:7]):+.3e}; TR1 gamma {g1:.3f} margin {tr1[1]:+.4f}, "
              f"TR2 gamma {g4:.3f} margin {tr2[1]:+.4f}; Lemma P covers {float(tr1[2].mid()) if tr1[0] else 0:.4f} / "
              f"{float(tr2[2].mid()) if tr2[0] else 0:.4f} rad of the zones (width {float((PI / 2 - PHI - 2 * PSI).mid()):.4f}),"
              f" rest by cells (worst {worst['TRrest']:+.3e})", flush=True)
        for r in fails[:3]:
            print("   fail:", r[0][1:3], r[2], r[4])
    print(f"{allpass} of {len(traps)} trapezoids certified (h = {h}, K = {K} source cells per arc, "
          f"{time.time() - t0:.0f} s)")
