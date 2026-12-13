"""Lemma D check for the disjunctive ledger (non-low convex paths) on the trapezoids where it holds (proof §13).

Lemma D. Let |R| = rho <= 1 and let delta_s be the per-source changes, with sizes n_s and inward cosines
c_s = -R.delta_s / (rho n_s). Put N(mu) = sum of n_s over sources with c_s <= mu. If for every lambda
    Phi(lambda) = N(lambda)^2 - 2 rho sum_{c_s <= lambda} c_s n_s  <=  1 - rho^2,
then |R + sum_{s in W} delta_s| <= 1 for EVERY switching set W. A sufficient pointwise form is N(mu) <= rho mu.

For each walk position this script reports:
- rho, and sup over mu >= MU0 of N(mu) / (rho mu)  (should be < 1 with margin);
- at positions on the unit circle, the number of outward switches (must be 0); below MU0 the sources are the
  tangent ones (t just behind the position), with N(mu) = (1 - 1/H1) arcsin(mu) in closed form;
- max Phi - (1 - rho^2) at non-tight positions.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from multiprocessing import Pool
from lif.calibration import source

MU0 = 0.002


def check(args, n_arc=1200, npos=1200):
    b, l, x1, policy, mirror = args
    a1, b1 = np.arctan2(1, x1), np.arctan2(1, b - x1 - l)
    if mirror:
        a1, b1 = b1, a1
    H1 = b / (1 / np.tan(a1) + 1 / np.tan(b1)); p1, q1 = np.sin(b1) / np.sin(a1 + b1), np.sin(a1) / np.sin(a1 + b1)
    t, m = source(n_arc=n_arc); ta, mu = t[-1], m[-1]; t, m = t[:-1], m[:-1]
    rel = lambda d: np.mod(d + np.pi / 2, 2 * np.pi); u = lambda d: np.stack([np.cos(d), np.sin(d)], -1)
    Sd = np.stack([t, t + np.pi], 1); Sm = np.stack([m, m], 1)
    if policy == "a":
        Td = np.stack([t, t + np.pi + a1, t + np.pi - b1], 1)
    else:
        Td = np.stack([t + np.pi, t + a1, t - b1], 1)
    Tm = np.stack([m, p1 * m, q1 * m], 1) / H1
    worst_ratio, worst_phi, bad_small = 0.0, -np.inf, 0
    for th in np.linspace(0, 2 * np.pi, npos)[1:-1]:
        kS, kT = rel(Sd) > th, rel(Td) > th
        R = (u(Sd) * (Sm * kS)[..., None]).sum((0, 1)) + 0.5 * mu * u(np.array(ta))
        if rel(ta + np.pi) > th:
            R = R + mu * u(np.array(ta + np.pi))
        dl = (u(Td) * (Tm * kT)[..., None]).sum(1) - (u(Sd) * (Sm * kS)[..., None]).sum(1)
        rho = np.linalg.norm(R); Rh = R / rho
        n = np.linalg.norm(dl, axis=1); nz = n > 1e-15
        if not nz.any():
            continue
        c = -(dl[nz] @ Rh) / n[nz]
        o = np.argsort(c); cs, ns = c[o], n[nz][o]; N = np.cumsum(ns)
        phi = N ** 2 - 2 * rho * np.cumsum(cs * ns)
        if rho < 1 - 1e-9:                                          # inside the disc: the Phi form, with slack
            worst_phi = max(worst_phi, phi.max() - (1 - rho ** 2))
            continue
        # on the unit circle (no slack): no switch may point outward, and N(mu) <= mu must hold down to small mu
        bad_small += int((cs < -1e-12).sum())
        big = cs >= MU0
        if big.any():
            worst_ratio = max(worst_ratio, (N[big] / (rho * cs[big])).max())
    return args, worst_ratio, worst_phi, bad_small


if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from disjunctive_map import job
    lines = open("results/logs/trapezoid_map.log").read().splitlines()
    und = [tuple(map(float, s.split()[:3])) for s in lines if s.startswith("   ")]
    und = [r for r in und if r[1] > 0]
    with Pool(4) as pool:
        ok = [r[:3] for r in pool.map(job, und) if r[6] <= 1.0005]
        jobs = [(b, l, x1, pol, mir) for b, l, x1 in ok for pol in "ab" for mir in (False, True)]
        res = pool.map(check, jobs)
    best = {}
    for args, ratio, phi, bad in res:
        key = args[:3]
        score = (bad > 0, phi > 0, ratio)
        if key not in best or score < best[key][0]:
            best[key] = (score, args, ratio, phi, bad)
    good = 0
    for key, (score, args, ratio, phi, bad) in sorted(best.items()):
        passed = bad == 0 and phi <= 0 and ratio < 1
        good += passed
        print(f"b={key[0]} l={key[1]} x1={key[2]:.4f} policy {args[3]} mirror {args[4]}: "
              f"sup N/(rho mu) (mu >= {MU0}) = {ratio:.4f}, max Phi - (1 - rho^2) = {phi:+.2e}, "
              f"outward switches on the circle {bad}  {'PASS' if passed else 'fail'}")
    print(f"{good} of {len(best)} trapezoids satisfy Lemma D's condition")
