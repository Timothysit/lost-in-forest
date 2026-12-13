"""Rigorous certificate for the outer-order exclusion (analogue of Temerev-Doria Lemma A.8) over the whole region

    S = {(a, b) : 0 < a, b <= 2 phi,  a + b <= 2 psi}     (symmetric, so it also covers the reflected placement).

Setting (width w = 1, see fivepoint.py): kL = cot a, kR = cot b, variables
    z = (xF, d, yB, yD, s, h),  xT = xF + d,  xM = kL h + s,
    F = (xF, 0), T = (xT, 0), B = (kL yB, yB), D = (kL + kR - kR yD, yD), M = (xM, h),
    domain  xF >= 0, d >= 0, s >= 0, 0 <= yB, yD <= h, 0 <= h <= HMAX_UP.
For an exceptional order (P0..P4) and rational vectors q_i with |q_i|^2 <= 1 (checked exactly),
    chain length >= sum_i q_i . (P_{i+1} - P_i) =: Lin(z; kL, kR),
which is affine in z with coefficients affine in (kL, kR). Its minimum over the domain has a closed form (min_lin).
Since Lin is affine in (kL, kR) for fixed z, its minimum over a box of (kL, kR) is attained at a corner; an
unbounded k-interval [K0, inf) is handled by requiring the k-coefficient (also linear in z) to be >= 0 on the domain.
A cell passes if every order has a certificate with min > ZETA_UP. All arithmetic in the check is exact
(Fractions); the only inputs are outward-rounded interval bounds for cot, zeta and HMAX (mpmath.iv).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import sys, os, json, time
from fractions import Fraction as Fr
import numpy as np
import cvxpy as cp
from mpmath import iv, mpf
from lif.fivepoint import exceptional_orders

iv.prec = 120
ORDERS = exceptional_orders()


# ---------------------------------------------------------------- rigorous constants
def _iv_asin(x):
    return iv.atan2(x, iv.sqrt(1 - x * x))


def _iv_constants():
    s = iv.mpf(1) / 6 + iv.mpf(4) / 3 * iv.sin(_iv_asin(iv.mpf(17) / 64) / 3)
    phi = _iv_asin(s)
    psi = iv.atan2(iv.mpf(1), 2 * iv.cos(phi))
    zeta = 2 * (iv.pi / 2 - phi - 2 * psi + iv.tan(phi) + iv.tan(psi))
    hmax = zeta / (1 + iv.sqrt(2))
    return phi, psi, zeta, hmax

PHI_IV, PSI_IV, ZETA_IV, HMAX_IV = _iv_constants()
def _exact(m):
    man, exp = mpf(m).man_exp                  # binary mantissa/exponent: exact conversion, no decimal rounding
    return Fr(man) * Fr(2) ** exp


up = lambda x: _exact(x.b)                     # exact rational >= the true value
lo = lambda x: _exact(x.a)                     # exact rational <= the true value
ZETA_UP, HMAX_UP = up(ZETA_IV), up(HMAX_IV)
TWO_PHI_DEG_UP = up(2 * PHI_IV * 180 / iv.pi)
TWO_PSI_DEG_UP = up(2 * PSI_IV * 180 / iv.pi)


def cot_bounds(a0_deg, a1_deg):
    """Rational [lo, hi] containing cot(a) for a in [a0, a1] (degrees); hi = None if a0 == 0."""
    r = lambda d: iv.mpf(d) * iv.pi / 180
    lo_ = lo(iv.cot(r(a1_deg)))
    hi_ = None if a0_deg == 0 else up(iv.cot(r(a0_deg)))
    return lo_, hi_


# ---------------------------------------------------------------- exact linear algebra
# affine point = (const_x, const_y, {var: (cx, cy)})
VARS = ("xF", "d", "yB", "yD", "s", "h")


def points(kL, kR, Z=Fr(0), O=Fr(1)):
    return {
        "F": ((Z, Z), {"xF": (O, Z)}),
        "T": ((Z, Z), {"xF": (O, Z), "d": (O, Z)}),
        "B": ((Z, Z), {"yB": (kL, O)}),
        "D": ((kL + kR, Z), {"yD": (-kR, O)}),
        "M": ((Z, Z), {"h": (kL, O), "s": (O, Z)}),
    }


def lin_coeffs(order, q, kL, kR, Z=Fr(0), O=Fr(1)):
    """Coefficients (c0, {var: c}) of sum_i q_i . (P_{i+1} - P_i). Works with Fractions or cvxpy expressions."""
    P = points(kL, kR, Z, O)
    c0 = Z; c = {v: Z for v in VARS}
    for i in range(4):
        qx, qy = q[i]
        for sign, lab in ((1, order[i + 1]), (-1, order[i])):
            (cx, cy), lin = P[lab]
            c0 += sign * (qx * cx + qy * cy)
            for v, (ax, ay) in lin.items():
                c[v] += sign * (qx * ax + qy * ay)
    return c0, c


def min_lin(c0, c, H):
    """Exact min over the domain of c0 + c.z; None if unbounded below."""
    if c["xF"] < 0 or c["d"] < 0 or c["s"] < 0:
        return None
    slope = c["h"] + min(Fr(0), c["yB"]) + min(Fr(0), c["yD"])
    return c0 + min(Fr(0), slope) * H


# ---------------------------------------------------------------- certificates from the convex program
def dual_q(order, a_deg, b_deg, hmax=float(HMAX_UP)):
    a, b = np.radians(a_deg), np.radians(b_deg)
    kL, kR = 1 / np.tan(a), 1 / np.tan(b)
    xF, d, yB, yD, s, h = (cp.Variable() for _ in range(6))
    P = {"F": cp.hstack([xF, 0]), "T": cp.hstack([xF + d, 0]), "B": cp.hstack([kL * yB, yB]),
         "D": cp.hstack([kL + kR - kR * yD, yD]), "M": cp.hstack([kL * h + s, h])}
    t = cp.Variable(4)
    socs = [cp.SOC(t[i], P[order[i + 1]] - P[order[i]]) for i in range(4)]
    cons = socs + [xF >= 0, d >= 0, s >= 0, yB >= 0, yD >= 0, yB <= h, yD <= h, h >= 0, h <= hmax]
    pr = cp.Problem(cp.Minimize(cp.sum(t)), cons)
    pr.solve(solver=cp.CLARABEL)
    q = []
    for sc in socs:
        dv = sc.dual_value                      # [lambda, mu_vec]; q = -mu (direction maximising q.v)
        mu = np.asarray(dv[1]).ravel() if isinstance(dv, list) else np.asarray(dv).ravel()[1:]
        q.append(-mu)
    return q, pr.value


def cell_q(order, kL_corners, kR_corners, H=float(HMAX_UP), delta=1e-7):
    """Maximise the worst corner value of the certified bound over q (a concave program)."""
    Q = cp.Variable((4, 2))
    q = [(Q[i, 0], Q[i, 1]) for i in range(4)]
    t = cp.Variable()
    cons = [cp.norm(Q[i]) <= 1 - 1e-6 for i in range(4)]
    for kL in kL_corners:
        for kR in kR_corners:
            c0, c = lin_coeffs(order, q, float(kL), float(kR), 0.0, 1.0)
            cons += [c["xF"] >= delta, c["d"] >= delta, c["s"] >= delta]
            slope = c["h"] + cp.minimum(0, c["yB"]) + cp.minimum(0, c["yD"])
            cons += [t <= c0 + H * cp.minimum(0, slope)]
    pr = cp.Problem(cp.Maximize(t), cons)
    pr.solve(solver=cp.CLARABEL)
    return [Q.value[i] for i in range(4)], pr.value


def rationalise(q):
    out = []
    for v in q:
        x, y = (Fr(float(c)).limit_denominator(10**9) for c in v)
        n2 = x * x + y * y
        if n2 > 1:                               # scale into the closed unit disk, exactly
            f = Fr(1) - Fr(1, 10**6)
            while (f * x) ** 2 + (f * y) ** 2 > 1:
                f -= Fr(1, 10**6)
            x, y = f * x, f * y
        assert x * x + y * y <= 1
        out.append((x, y))
    return out


def check_cell(order, q, kLb, kRb):
    """Certified lower bound of the chain over the cell, or None. kLb = (lo, hi or None)."""
    vals = []
    kLs = [kLb[0]] + ([kLb[1]] if kLb[1] is not None else [])
    kRs = [kRb[0]] + ([kRb[1]] if kRb[1] is not None else [])
    for kL in kLs:
        for kR in kRs:
            v = min_lin(*lin_coeffs(order, q, kL, kR), HMAX_UP)
            if v is None:
                return None
            vals.append(v)
    # unbounded directions in k: the coefficient of k (independent of the other k) must be >= 0 on the domain
    for which, kb in (("L", kLb), ("R", kRb)):
        if kb[1] is None:
            k0L, k0R = kLb[0], kRb[0]
            c0a, ca = lin_coeffs(order, q, k0L, k0R)
            c0b, cb = lin_coeffs(order, q, k0L + (1 if which == "L" else 0), k0R + (1 if which == "R" else 0))
            g0 = c0b - c0a; g = {v: cb[v] - ca[v] for v in VARS}
            m = min_lin(g0, g, HMAX_UP)
            if m is None or m < 0:
                return None
    return min(vals)


def certify_cell(a0, a1, b0, b1, depth=0, maxdepth=6, log=None):
    """Return list of (cell, worst certified bound) or raise if a cell cannot be certified."""
    if a0 + b0 > TWO_PSI_DEG_UP or a0 > TWO_PHI_DEG_UP or b0 > TWO_PHI_DEG_UP:
        return []                                # cell entirely outside S
    kLb, kRb = cot_bounds(a0, a1), cot_bounds(b0, b1)
    # trivial bound: every chain passes through B and D, whose horizontal separation is
    # cT - kL yB - kR yD >= (kL + kR)(1 - h) >= (kL + kR)(1 - HMAX)
    triv = (kLb[0] + kRb[0]) * (1 - HMAX_UP)
    if triv > ZETA_UP:
        return [((a0, a1, b0, b1), triv)]
    am, bm = (a0 + a1) / 2, (b0 + b1) / 2
    worst = None
    for o in ORDERS:
        if kLb[1] is None or kRb[1] is None:
            q, val = dual_q(o, am, bm)
        else:
            q, val = cell_q(o, kLb, kRb)
        v = check_cell(o, rationalise(q), kLb, kRb)
        if v is None or v <= ZETA_UP:
            if depth >= maxdepth:
                raise RuntimeError(f"cannot certify cell {(a0, a1, b0, b1)} order {o}: {v}")
            out = []
            for (x0, x1) in ((a0, am), (am, a1)):
                for (y0, y1) in ((b0, bm), (bm, b1)):
                    out += certify_cell(x0, x1, y0, y1, depth + 1, maxdepth, log)
            return out
        worst = v if worst is None else min(worst, v)
    return [((a0, a1, b0, b1), worst)]


def job(cell):
    return certify_cell(*cell)


if __name__ == "__main__":
    from multiprocessing import Pool
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    top = float(TWO_PHI_DEG_UP)
    edges = [0.0] + list(np.arange(1.25, top, step)) + [top]
    edges = [Fr(str(round(e, 6))) for e in edges[:-1]] + [TWO_PHI_DEG_UP]
    cells = [(float(edges[i]), float(edges[i + 1]), float(edges[j]), float(edges[j + 1]))
             for i in range(len(edges) - 1) for j in range(len(edges) - 1)]
    # last edge must cover 2phi: use the rational upper bound as a float rounded up
    cells = [(a0, a1 if a1 < top else top + 1e-9, b0, b1 if b1 < top else top + 1e-9) for a0, a1, b0, b1 in cells]
    t0 = time.time()
    print(f"ZETA_UP={float(ZETA_UP):.12f} HMAX_UP={float(HMAX_UP):.12f} 2phi<={float(TWO_PHI_DEG_UP):.9f} "
          f"2psi<={float(TWO_PSI_DEG_UP):.9f}; {len(cells)} initial cells, {len(ORDERS)} orders", flush=True)
    with Pool(16) as p:
        res = [r for rs in p.map(job, cells) for r in rs]
    worst = min(res, key=lambda r: r[1])
    print(f"certified {len(res)} cells in {time.time() - t0:.0f}s; worst certified lower bound "
          f"{float(worst[1]):.6f} > zeta_up {float(ZETA_UP):.6f} on cell {worst[0]}")
    json.dump([dict(cell=c, bound=float(v)) for c, v in res], open("results/fivepoint_certificate.json", "w"), indent=1)
