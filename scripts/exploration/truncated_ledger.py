"""Step 3 of §14: the angular (convex-path) ledger for the truncated-caliper measure nu_g on T(g, g).

nu_g: unit density on [t1, 90-2g] and [90+2g, 180-t1], atom 2 sin 2g at -90 deg, with 2 sin t1 = cos 2g.
Escape inequality for T(g, g) normalised to height 1: h(t) + q h(t+pi+g) + q h(t+pi-g) >= 1, q = 1/(2 cos g).
For a convex CCW path with the atom on the gap normal, the ledger removes the vectors in CCW angular order from the
gap normal, the atom split f (first) / 1-f (last). Reports min_f max |R| (needs <= 1) and the angular gaps between
the leg-atom images and the arc blocks (block separation).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np

D = np.radians


def t1_of(g):
    return np.arcsin(np.cos(2 * g) / 2)


def L_of(g):
    return np.pi - 4 * g - 2 * t1_of(g) + 2 * np.sin(2 * g)


def vectors(g, t1=None, n_arc=2000, atom=None):
    t1 = t1_of(g) if t1 is None else t1
    atom = 2 * np.sin(2 * g) if atom is None else atom
    def mid(lo, hi):
        e = np.linspace(lo, hi, n_arc + 1); return (e[1:] + e[:-1]) / 2, np.diff(e)
    a1, m1 = mid(t1, np.pi / 2 - 2 * g); a2, m2 = mid(np.pi / 2 + 2 * g, np.pi - t1)
    t = np.r_[a1, a2, -np.pi / 2]; m = np.r_[m1, m2, atom]
    q = 1 / (2 * np.cos(g))
    dirs = np.r_[t, t + np.pi + g, t + np.pi - g]
    mass = np.r_[m, q * m, q * m]
    src = np.tile(np.arange(len(t)), 3); role = np.repeat([0, 1, 2], len(t))
    return dirs, mass, src, role, len(t) - 1


def angular_ledger(g, n_arc=2000, nf=401, **kw):
    dirs, mass, src, role, ia = vectors(g, n_arc=n_arc, **kw)
    U = np.c_[np.cos(dirs), np.sin(dirs)] * mass[:, None]
    is_atom = (src == ia) & (role == 0)
    rel = np.mod(dirs + np.pi / 2, 2 * np.pi)
    order = np.argsort(rel, kind="stable"); order = order[~is_atom[order]]
    Vat = U[is_atom].sum(0)
    best = None
    for f in np.linspace(0, 1, nf):
        steps = np.vstack([f * Vat, U[order], (1 - f) * Vat])
        R = steps.sum(0) - np.cumsum(steps, 0)
        n = np.linalg.norm(R[:-1], axis=1)
        if best is None or n.max() < best[0]:
            best = (n.max(), f, np.degrees(rel[order]), n[1:len(order) + 1])
    return best, np.linalg.norm(U.sum(0)), mass.sum()


def blocks(g):
    """Angular intervals (deg, measured CCW from the gap normal -90) of every block."""
    t1 = t1_of(g)
    out = {}
    for name, lo, hi in [("arcB", t1, np.pi / 2 - 2 * g), ("arcA", np.pi / 2 + 2 * g, np.pi - t1)]:
        for r, sh in [("", 0), ("+leg", np.pi + g), ("-leg", np.pi - g)]:
            out[name + r] = tuple(np.mod(np.degrees(np.array([lo, hi]) + sh + np.pi / 2), 360))
    out["atom+leg"] = (np.degrees(np.pi + g - np.pi / 2 + np.pi / 2) % 360,) * 2
    out["atom-leg"] = (np.degrees(np.pi - g) % 360,) * 2
    return out


if __name__ == "__main__":
    for gd in [27.555, 28.0, 28.5, 29.0, 29.3, 29.6, 29.7, 30.0, 30.5, 30.8, 31.5]:
        g = D(gd)
        (m, f, rel, n), bal, tot = angular_ledger(g)
        # where is max attained
        k = np.argmax(n)
        print(f"g={gd:6.3f}  t1={np.degrees(t1_of(g)):7.3f}  2t1-g={np.degrees(2*t1_of(g)-g):+7.3f}  "
              f"mass={tot:.6f} L={L_of(g):.6f} bal={bal:.1e}  min_f max|R|={m:.6f} (f={f:.3f}) at rel {rel[k]:.2f}")


def vectors_ab(a, b, n_arc=2000):
    """Scalene guess: nu_s with s = a + b (2g -> s), on T(a, b) of height 1."""
    s = a + b
    t1 = np.arcsin(np.cos(s) / 2)
    def mid(lo, hi):
        e = np.linspace(lo, hi, n_arc + 1); return (e[1:] + e[:-1]) / 2, np.diff(e)
    a1, m1 = mid(t1, np.pi / 2 - s); a2, m2 = mid(np.pi / 2 + s, np.pi - t1)
    t = np.r_[a1, a2, -np.pi / 2]; m = np.r_[m1, m2, 2 * np.sin(s)]
    p, q = np.sin(b) / np.sin(s), np.sin(a) / np.sin(s)
    dirs = np.r_[t, t + np.pi + a, t + np.pi - b]
    mass = np.r_[m, p * m, q * m]
    return dirs, mass, len(t) - 1, len(t)


def angular_ledger_ab(a, b, n_arc=1500, nf=201, mirror=False):
    dirs, mass, ia, n = vectors_ab(a, b, n_arc)
    if mirror:
        dirs = np.pi - dirs
    U = np.c_[np.cos(dirs), np.sin(dirs)] * mass[:, None]
    atom_dir = -np.pi / 2 if not mirror else 3 * np.pi / 2
    is_atom = np.zeros(len(dirs), bool); is_atom[ia] = True
    rel = np.mod(dirs - atom_dir, 2 * np.pi)
    if mirror:
        rel = np.mod(-(dirs - atom_dir), 2 * np.pi)     # traverse in the mirrored sense
    order = np.argsort(rel, kind="stable"); order = order[~is_atom[order]]
    Vat = U[ia]
    best = None
    for f in np.linspace(0, 1, nf):
        steps = np.vstack([f * Vat, U[order], (1 - f) * Vat])
        R = steps.sum(0) - np.cumsum(steps, 0)
        m = np.linalg.norm(R[:-1], axis=1).max()
        best = m if best is None else min(best, m)
    return best, np.linalg.norm(U.sum(0))
