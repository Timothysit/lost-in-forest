"""Balanced support calibration (Temerev-Doria style) for thin triangles, using Zalgaller's strip dual measure.

Triangle T(a, b): base on the x-axis, base angles a (left), b (right), normalised to min-width w = 1 here
(lengths are compared with ZETA). For a source orientation t the escape inequality is
    h(t) + p h(t+pi+a) + q h(t+pi-b) >= 1,   p = sin b / sin(a+b), q = sin a / sin(a+b)  (width-normalised),
and u_t + p u_{t+pi+a} + q u_{t+pi-b} = 0 (balance).
Source measure nu (Zalgaller frame: B = 0, A = (sec phi, 0), C = (tan psi, 1)):
    density 1 on [phi, 90-2psi] (B-arc normals) and on [90+2psi, 180-phi] (A-arc normals),
    atom mu = 2 sin 2psi at t = -90 deg (normal of AB, away from C).
Total mass = ZETA, so integrating the escape inequality gives  sum_j h(v_j) >= ZETA.
Abel summation (Lemma 4.2 of 2607.24483): sum_j h(v_j) = sum_i R_{i+1} . (P_{i+1} - P_i), with R the suffix sums
of the vectors in temporal order of their supporting vertices; |R| <= 1 throughout gives len >= ZETA.
"""
import numpy as np
from lif.zalgaller import phi, psi, ZETA

MU = 2 * np.sin(2 * psi)


def source(n_arc=400, rot=0.0, mirror=False):
    """Discretised nu: arrays (t, mass). mirror reflects the source frame (t -> pi - t)."""
    def mid(lo, hi):
        e = np.linspace(lo, hi, n_arc + 1); return (e[1:] + e[:-1]) / 2, np.diff(e)
    t1, m1 = mid(phi, np.pi/2 - 2*psi)
    t2, m2 = mid(np.pi/2 + 2*psi, np.pi - phi)
    t = np.r_[t1, t2, -np.pi/2]; m = np.r_[m1, m2, MU]
    if mirror:
        t = np.pi - t
    return t + rot, m


def vectors(a_deg, b_deg, **kw):
    """Balanced vector family: (directions, masses, source index, role) with role 0 = long side, 1 = p, 2 = q."""
    a, b = np.radians(a_deg), np.radians(b_deg)
    p, q = np.sin(b) / np.sin(a + b), np.sin(a) / np.sin(a + b)
    t, m = source(**kw)
    dirs = np.r_[t, t + np.pi + a, t + np.pi - b]
    mass = np.r_[m, p * m, q * m]
    role = np.repeat([0, 1, 2], len(t))
    src = np.tile(np.arange(len(t)), 3)
    return dirs, mass, src, role


def ledger(P, a_deg, b_deg, tie_tol=1e-9, **kw):
    """Assign each vector to a supporting vertex of P (ties -> latest or earliest, both reported) and return
    dict with support total S = sum h(v_j), Abel bound check, and suffix-state norms |R_i| on each segment."""
    dirs, mass, src, role = vectors(a_deg, b_deg, **kw)
    U = np.c_[np.cos(dirs), np.sin(dirs)]
    proj = U @ P.T                                     # (J, N+1)
    h = proj.max(1)
    out = {}
    for name, pick in (("late", lambda row, mx: np.flatnonzero(row >= mx - tie_tol)[-1]),
                       ("early", lambda row, mx: np.flatnonzero(row >= mx - tie_tol)[0])):
        idx = np.array([pick(r, mx) for r, mx in zip(proj, h)])
        V = U * mass[:, None]
        N = len(P) - 1
        add = np.zeros((N + 1, 2)); np.add.at(add, idx, V)
        R = np.cumsum(add[::-1], 0)[::-1]                # R[i] = sum of vectors at vertices >= i
        seg = np.diff(P, axis=0)
        out[name] = dict(R=R[1:], normR=np.linalg.norm(R[1:], axis=1), abel=(R[1:] * seg).sum(),
                         idx=idx)
    # split vectors whose support is an edge (early/late differ) between its two ends: one common fraction per
    # source block, chosen to minimise max |R| (the atom is the only such block for generic paths)
    e, l = out["early"]["idx"], out["late"]["idx"]
    tied = np.flatnonzero(e != l)
    if len(tied):
        V = U * mass[:, None]; N = len(P) - 1; seg = np.diff(P, axis=0)
        best = None
        for f in np.linspace(0, 1, 2001):
            add = np.zeros((N + 1, 2))
            np.add.at(add, l, V); np.add.at(add, l[tied], -f * V[tied]); np.add.at(add, e[tied], f * V[tied])
            R = np.cumsum(add[::-1], 0)[::-1][1:]
            m = np.linalg.norm(R, axis=1).max()
            if best is None or m < best[0]:
                best = (m, f, R)
        out["split"] = dict(f=best[1], R=best[2], normR=np.linalg.norm(best[2], axis=1), abel=(best[2] * seg).sum())
    else:
        out["split"] = out["late"]
    S = (h * mass).sum()
    out["S"] = S; out["len"] = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); out["total_mass"] = mass.sum()
    out["balance"] = np.linalg.norm((U * mass[:, None]).sum(0))
    return out


if __name__ == "__main__":
    from lif.zalgaller import curve
    P = curve(400, 4, circumscribed=True)
    for a, b in [(10, 20), (20, 30), (25, 30), (5, 33)]:
        L = ledger(P, a, b)
        print(f"T({a},{b}): S={L['S']:.6f} (ZETA {ZETA:.6f})  len={L['len']:.6f}  balance={L['balance']:.1e}  "
              f"max|R| late {L['late']['normR'].max():.4f} early {L['early']['normR'].max():.4f} split {L['split']['normR'].max():.8f} "
              f"abel {L['late']['abel']:.6f}")


def hull_edges(P):
    """Outward normals (angles) of the convex hull edges of P."""
    from scipy.spatial import ConvexHull
    H = ConvexHull(P); V = P[H.vertices]                 # CCW
    E = np.roll(V, -1, 0) - V
    return np.arctan2(-E[:, 0], E[:, 1]) - 0.0 + 0.0 * E[:, 0]  # outward normal of CCW edge = rotate -90


def best_marking(P, a_deg, b_deg, n_arc=200):
    """Rotate the source so its atom sits on the outward normal of a hull edge (atom split between the edge's ends),
    try both mirror frames, and return (max|R|, S, rot, mirror) minimising max|R|."""
    best = None
    for n_ang in hull_edges(P):
        n_ang = np.arctan2(np.sin(n_ang), np.cos(n_ang))
        for mir in (False, True):
            atom = -np.pi/2 if not mir else np.pi + np.pi/2
            rot = n_ang - atom
            L = ledger(P, a_deg, b_deg, n_arc=n_arc, rot=rot, mirror=mir, tie_tol=1e-7)
            m = L["split"]["normR"].max()
            if best is None or m < best[0]:
                best = (m, L["S"], rot, mir)
    return best


def angular_ledger(a_deg, b_deg, n_arc=2000, mirror=False):
    """Path-independent ledger for CONVEX paths traversed CCW with the atom on the gap normal.
    Vectors are removed in CCW angular order starting just after the gap normal; the atom is split, a fraction f
    removed first (at A) and 1-f last (at B). Returns min over f of max over theta |R(theta)|, and the argmin f."""
    dirs, mass, src, role = vectors(a_deg, b_deg, n_arc=n_arc, mirror=mirror)
    atom_dir = -np.pi/2 if not mirror else np.pi + np.pi/2
    U = np.c_[np.cos(dirs), np.sin(dirs)] * mass[:, None]
    is_atom = np.isclose(np.mod(dirs - atom_dir, 2*np.pi), 0) & (role == 0)
    rel = np.mod(dirs - atom_dir, 2*np.pi)
    order = np.argsort(rel, kind="stable")
    order = order[~is_atom[order]]
    Vat = U[is_atom].sum(0)
    best = None
    for f in np.linspace(0, 1, 401):
        steps = np.vstack([f * Vat, U[order], (1 - f) * Vat])
        total = steps.sum(0)                               # ~0
        R = total - np.cumsum(steps, 0)                    # state after each removal
        m = np.linalg.norm(R[:-1], axis=1).max()
        if best is None or m < best[0]:
            best = (m, f)
    return best


def angular_walk(a_deg, b_deg, n_arc=400):
    """Angular-order vector list (CCW from the gap normal) split into the gnomon-style blocks:
    returns (Vhalf, sectorA, Z1, Z2, sectorB) with sectorA = vectors before the first corner-window atom,
    sectorB = vectors after the second; Vhalf = half of the gap atom."""
    dirs, mass, src, role = vectors(a_deg, b_deg, n_arc=n_arc)
    U = np.c_[np.cos(dirs), np.sin(dirs)] * mass[:, None]
    atom_src = src.max()                                   # atom is the last source
    is_atom0 = (src == atom_src) & (role == 0)
    z = np.flatnonzero((src == atom_src) & (role != 0))
    rel = np.mod(dirs + np.pi/2, 2*np.pi)
    zr = np.sort(rel[z]); z_order = z[np.argsort(rel[z])]
    others = np.flatnonzero(src != atom_src)
    others = others[np.argsort(rel[others], kind="stable")]
    A = others[rel[others] < zr[0]]; B = others[rel[others] > zr[1]]
    assert len(A) + len(B) == len(others), "a continuous block falls between the two corner atoms"
    return U[is_atom0].sum(0) / 2, U[A], U[z_order[0]], U[z_order[1]], U[B]


def migrated_ledger_max(a_deg, b_deg, n_arc=400):
    """max |R| over all walks P, 1/2 Z0, A\\P, Z1, Z2, B\\S, 1/2 Z0, S (P prefix of A, S suffix of B)."""
    H, A, Z1, Z2, B = angular_walk(a_deg, b_deg, n_arc)
    best = 0.0
    for i in range(0, len(A) + 1, max(1, len(A) // 60)):
        for j in range(0, len(B) + 1, max(1, len(B) // 60)):
            steps = np.vstack([A[:i], H, A[i:], Z1, Z2, B[:len(B) - j], H, B[len(B) - j:]])
            R = -np.cumsum(steps, 0)                   # total is 0, so the suffix state = -(prefix sum)
            best = max(best, np.linalg.norm(R[:-1], axis=1).max())
    return best
