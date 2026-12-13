"""Disjunctive (strip-or-leg-triangle) calibration for symmetric trapezoids, convex paths only (proof §12).
At each strip source the path either has width >= 1 (strip inequality) or escapes the leg triangle T1 at both matching
orientations (T1 inequality scaled by 1/H1). The worst ledger state over all switching sets is computed per position
as max_e sum_s max(option values)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from lif.calibration import source
D = np.degrees
NE = 720; ANG = np.linspace(0, 2*np.pi, NE, endpoint=False); E = np.c_[np.cos(ANG), np.sin(ANG)]
POS = np.linspace(0, 2*np.pi, 1200)[1:-1]
def contrib(dirs, ms, split=None):
    """(n_pos, NE) array: e . (sum of this option's vectors not yet removed at each position).
    split = f: vectors exactly on the gap normal are removed f first, (1-f) last."""
    rel = np.mod(dirs + np.pi/2, 2*np.pi)
    U = np.c_[np.cos(dirs), np.sin(dirs)] * ms[:, None]
    on_gap = np.isclose(rel, 0) | np.isclose(rel, 2*np.pi)
    keep = (rel[None, :] > POS[:, None]) & ~on_gap[None, :]
    V = keep.astype(float) @ U
    if split is not None:
        V += (1 - split) * U[on_gap].sum(0)[None, :]
    return V @ E.T
def worst(b, l, n_arc=200):
    g1 = np.arctan(1 / ((b - l) / 2)); H1 = (b / 2) * np.tan(g1); p1 = 1 / (2*np.cos(g1))
    t, m = source(n_arc=n_arc)
    # arcs: adversary chooses S or T1a (our policy for arc sources: T1a); sum of pointwise maxima
    arc = 0
    for ts, ms in zip(t[:-1], m[:-1]):
        S = contrib(np.array([ts, ts+np.pi]), np.array([ms, ms]))
        Ta = contrib(np.array([ts, ts+np.pi+g1, ts+np.pi-g1]), np.array([1, p1, p1])*ms/H1)
        arc = arc + np.maximum(S, Ta)
    ta, mu = t[-1], m[-1]
    # atom not switched: strip, best split f0
    w_noW = min((arc + contrib(np.array([ta, ta+np.pi]), np.array([mu, mu]), f)).max() for f in np.linspace(0, 1, 21))
    # atom switched: mix theta*T1a + (1-theta)*T1b, best (theta, f1)
    best = (9,)
    for th in np.linspace(0, 1, 11):
        dirs = np.array([ta, ta+np.pi+g1, ta+np.pi-g1, ta+np.pi, ta+g1, ta-g1])
        ms = np.r_[th*np.array([1, p1, p1]), (1-th)*np.array([1, p1, p1])] * mu / H1
        for f in np.linspace(0, 1, 21):
            v = (arc + contrib(dirs, ms, f)).max()
            if v < best[0]: best = (v, th, f)
    return D(g1), H1, w_noW, best
for b, l in [(3.5, 0.3), (3.5, 0.8), (3.0, 0.8), (3.9, 0.8)]:
    g, H1, a, (bw, th, f) = worst(b, l)
    print(f"b={b} l={l}: legs {g:.2f}, H1={H1:.4f}: worst|R| atom-strip {a:.5f}; atom-switched best {bw:.5f} (theta={th:.1f}, f={f:.2f})", flush=True)
print("--- anatomy: arcs on strip, atom on T1a (b=3.5, l=0.3)")
b, l = 3.5, 0.3
g1 = np.arctan(1 / ((b - l) / 2)); H1 = (b / 2) * np.tan(g1); p1 = 1 / (2*np.cos(g1))
t, m = source(n_arc=200)
arcS = sum(contrib(np.array([ts, ts+np.pi]), np.array([ms, ms])) for ts, ms in zip(t[:-1], m[:-1]))
ta, mu = t[-1], m[-1]
for f in (0.0, 0.5, 1.0):
    tot = arcS + contrib(np.array([ta, ta+np.pi+g1, ta+np.pi-g1]), np.array([1, p1, p1])*mu/H1, f)
    k = np.unravel_index(tot.argmax(), tot.shape)
    print(f"f={f}: max {tot.max():.5f} at absolute direction {D(POS[k[0]])-90:.2f} (R direction {D(ANG[k[1]]):.1f})")
tot = arcS + contrib(np.array([ta, ta+np.pi]), np.array([mu, mu]), 0.5)
print("reference (atom on strip):", tot.max())
