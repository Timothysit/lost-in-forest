"""(Superseded by the interval-arithmetic corner_slack_iv.py. Known nit: cells straddling alpha+beta = 2psi
use sin(alpha+beta) slightly below sin(2psi) in Pmax; negligible against the margin.)

Certified slack lemma for Proposition C (corner-boundary sharpness).

Claim: for all (alpha, beta) in R = {alpha, beta in [2psi - 2phi, 2phi], alpha + beta >= 2psi} and all t with
|t + 90deg| >= psi (mod 360) such that one of t, t+pi+alpha, t+pi-beta lies (mod 2pi) in
Z0 = [90deg - 2psi + 4.5deg, 90deg + 2psi - 4.5deg], the Zalgaller constraint satisfies F(t) >= 1 + ETA0.

Method: exact support function h of Zalgaller's curve (max over A, B, C, the four arc endpoints, and the two unit
arcs on their normal ranges). Grid in (alpha, beta) with spacing DA and in t with spacing DT. Lipschitz bounds:
  |dF/dt| <= (1 + p + q) R,  |dF/dalpha|, |dF/dbeta| <= 2 * Pmax * R + R,  with R = sec(phi) + 1 >= max |point|,
  Pmax = 1 / sin^2(alpha+beta) bound on |dp|, |dq| (sin(alpha+beta) >= sin(2psi) on R, and alpha+beta <= 4phi < 90).
Membership is tested on Z0 enlarged by the cell half-widths, and the |t+90| >= psi cut shrunk by DT/2, so every
(t, alpha, beta) in a cell that satisfies the hypothesis has a grid point whose test covers it.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from lif.zalgaller import phi, psi

D = np.pi / 180
A = np.array([1 / np.cos(phi), 0.0]); B = np.zeros(2); C = np.array([np.tan(psi), 1.0])
u = lambda th: np.stack([np.cos(th), np.sin(th)], -1)
ENDS = [u(phi), u(np.pi / 2 - 2 * psi), A + u(np.pi / 2 + 2 * psi), A + u(np.pi - phi)]


def h(th):
    U = u(th)
    vals = np.max(np.stack([U @ P for P in [A, B, C] + ENDS]), 0)
    tm = np.mod(th, 2 * np.pi)
    vals = np.where((tm >= phi) & (tm <= np.pi / 2 - 2 * psi), np.maximum(vals, 1.0), vals)
    vals = np.where((tm >= np.pi / 2 + 2 * psi) & (tm <= np.pi - phi), np.maximum(vals, U @ A + 1.0), vals)
    return vals


R_LIP = 1 / np.cos(phi) + 1
Z0 = (np.pi / 2 - 2 * psi + 4.5 * D, np.pi / 2 + 2 * psi - 4.5 * D)


def run(DA, DT, eta0):
    lo, hi = 2 * psi - 2 * phi, 2 * phi
    grid = np.arange(lo, hi + DA, DA)
    t = np.arange(-np.pi, np.pi, DT)
    Pmax = 1 / np.sin(2 * psi) ** 2
    LA = 2 * Pmax * R_LIP + R_LIP
    worst = np.inf; cells = 0
    for a in grid:
        for b in grid:
            if a + b < 2 * psi - DA:          # cell entirely outside R
                continue
            a_, b_ = min(max(a, lo), hi), min(max(b, lo), hi)
            p, q = np.sin(b_) / np.sin(a_ + b_), np.sin(a_) / np.sin(a_ + b_)
            F = h(t) + p * h(t + np.pi + a_) + q * h(t + np.pi - b_)
            # enlarged membership (cell half-widths DA/2 in the angle shift, DT/2 in t)
            enl = DA / 2 + DT / 2
            def inZ(x):
                x = np.mod(x, 2 * np.pi); return (x >= Z0[0] - enl) & (x <= Z0[1] + enl)
            far = np.abs(np.mod(t + np.pi / 2 + np.pi, 2 * np.pi) - np.pi) >= psi - DT / 2
            aff = far & (inZ(t) | inZ(t + np.pi + a_) | inZ(t + np.pi - b_))
            if not aff.any():
                continue
            err = (1 + p + q) * R_LIP * DT / 2 + LA * DA          # half-cell in t, half-cell in each of alpha, beta
            worst = min(worst, (F[aff] - 1).min() - err)
            cells += 1
    return worst, cells


if __name__ == "__main__":
    ETA0 = 0.02
    worst, cells = run(DA=0.001, DT=0.0003, eta0=ETA0)
    print(f"{cells} parameter cells; certified min over cells of (F - 1 - Lipschitz error) = {worst:.4f}")
    print("SLACK LEMMA", "HOLDS" if worst >= ETA0 else "FAILS", f"with ETA0 = {ETA0}")
