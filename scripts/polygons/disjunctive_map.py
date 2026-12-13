"""Disjunctive calibration (strip or leg triangle) for convex paths that are NOT low over their chord, on every
undecided trapezoid of the map (asymmetric legs allowed).

Atom on the gap normal stays on the strip (the path has width >= 1 there). Each arc source t may switch from the
strip pair (u_t, u_{t+pi}) to the leg-triangle triple at one of the two rotations, scaled by 1/H1. The worst ledger
state over all switching sets is computed position by position as max_e sum_s max(option values); the policy
(which rotation of T1 to use) and the mirror frame are chosen to minimise it.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from lif.calibration import source

NE = 360; ANG = np.linspace(0, 2 * np.pi, NE, endpoint=False); E = np.c_[np.cos(ANG), np.sin(ANG)]
POS = np.linspace(0, 2 * np.pi, 900)[1:-1]


def contrib(dirs, ms, split=None):
    rel = np.mod(dirs + np.pi / 2, 2 * np.pi)
    U = np.c_[np.cos(dirs), np.sin(dirs)] * ms[:, None]
    on_gap = np.isclose(rel, 0) | np.isclose(rel, 2 * np.pi)
    keep = (rel[None, :] > POS[:, None]) & ~on_gap[None, :]
    V = keep.astype(float) @ U
    if split is not None:
        V += (1 - split) * U[on_gap].sum(0)[None, :]
    return V @ E.T


def worst(a1, b1, H1, policy, n_arc=120):
    p1, q1 = np.sin(b1) / np.sin(a1 + b1), np.sin(a1) / np.sin(a1 + b1)
    t, m = source(n_arc=n_arc)
    arc = 0
    for ts, ms in zip(t[:-1], m[:-1]):
        S = contrib(np.array([ts, ts + np.pi]), np.array([ms, ms]))
        if policy == "a":
            Tt = contrib(np.array([ts, ts + np.pi + a1, ts + np.pi - b1]), np.array([1, p1, q1]) * ms / H1)
        else:
            Tt = contrib(np.array([ts + np.pi, ts + a1, ts - b1]), np.array([1, p1, q1]) * ms / H1)
        arc = arc + np.maximum(S, Tt)
    ta, mu = t[-1], m[-1]
    return min((arc + contrib(np.array([ta, ta + np.pi]), np.array([mu, mu]), f)).max() for f in np.linspace(0, 1, 11))


def job(row):
    b, l, x1 = row
    x2 = x1 + l
    a1, b1 = np.arctan2(1, x1), np.arctan2(1, b - x2)          # leg angles at the left and right base vertices
    H1 = b / (1 / np.tan(a1) + 1 / np.tan(b1))
    best = min(worst(A, B, H1, pol) for A, B in ((a1, b1), (b1, a1)) for pol in ("a", "b"))
    return b, l, x1, np.degrees(a1), np.degrees(b1), H1, best


if __name__ == "__main__":
    lines = open("results/logs/trapezoid_map.log").read().splitlines()
    und = [tuple(map(float, s.split()[:3])) for s in lines if s.startswith("   ")]
    und = [r for r in und if r[1] > 0]                            # genuine trapezoids
    with Pool(4) as pool:
        res = pool.map(job, und)
    ok = [r for r in res if r[6] <= 1 + 1e-6]
    print(f"{len(res)} undecided genuine trapezoids; ledger stays in the unit disc (non-low convex paths) for {len(ok)}")
    print("top length >= zeta - 2 = 0.2783 (low convex paths excluded by Lemma L) for",
          sum(1 for r in res if r[1] >= 0.2783))
    for r in sorted(res, key=lambda r: -r[6])[:12]:
        print("  b=%.1f l=%.1f x1=%.3f legs (%.1f, %.1f) H1=%.3f worst |R| %.5f" % r)
