"""Free-direction test for convex polygons (proof_thin_triangles.md §11, Proposition N).

Escape from a convex polygon K at orientation r is a disjunction over the *circuits* of K's side normals
(minimal positively dependent subsets: opposite pairs and positively spanning triples):
    Gamma escapes K at r  <=>  max_c F_c(r) >= 0,
    F_c(r) = sum_i lam_i h_Gamma(n_i rotated by -r) - sum_i lam_i b_i,   sum_i lam_i n_i = 0, lam > 0.
Z = Zalgaller's curve scaled to the min width w = 1 of K, placed in its own frame (B = 0, A = (sec phi, 0),
C = (tan psi, 1)). Z escapes the width strip at every orientation; on its arc normals the strip is tight.

Proposition N: if for some arc normal t of Z the curve is *free* (some circuit other than the width strip has
F_c > 0) at BOTH orientations that put t on a width line (t on the bottom normal, and t on the top normal), then
replacing a short piece of that arc by its chord gives a shorter escape path, so E(K) < zeta w. The same test is
run for the mirror image of Z.

Corollary G (sufficient for E(K) = zeta w): K contains a triangle of height w in the Theorem A region with base
and apex on the two width lines, or a w x l rectangle with w^2 + l^2 >= (zeta w)^2 (Jones-Schaer criterion, as quoted
by Finch-Wetzel 2004; l >= sqrt(zeta^2 - 1) w = 2.0471 w).
"""
import itertools
import numpy as np
from lif.zalgaller import phi, psi, ZETA

D = np.degrees
A_ = np.array([1 / np.cos(phi), 0.0]); B_ = np.zeros(2); C_ = np.array([np.tan(psi), 1.0])
ARC_B = (phi, np.pi / 2 - 2 * psi)              # normals of the arc about B
ARC_A = (np.pi / 2 + 2 * psi, np.pi - phi)      # normals of the arc about A
COT2PHI, TWO_PSI, TWO_PHI = 1 / np.tan(2 * phi), 2 * psi, 2 * phi


def _u(s):
    s = np.atleast_1d(s); return np.c_[np.cos(s), np.sin(s)]


def _arc_h(s, c, a, b):
    inside = np.mod(s - a, 2 * np.pi) <= (b - a)
    ends = np.maximum(_u(s) @ (c + _u(a)[0]), _u(s) @ (c + _u(b)[0]))
    return np.where(inside, _u(s) @ c + 1, ends)


def hZ(s, mirror=False):
    """Exact support function of Zalgaller's curve (width 1); mirror reflects it in the y-axis."""
    s = np.atleast_1d(np.asarray(s, float))
    if mirror:
        s = np.pi - s
    v = (_u(s) @ np.array([A_, B_, C_]).T).max(1)
    v = np.maximum(v, _arc_h(s, B_, *ARC_B))
    return np.maximum(v, _arc_h(s, A_, *ARC_A))


def circuits(V):
    """Circuits of a CCW convex polygon: list of (normal angles, lam, rhs) with sum lam n = 0."""
    V = np.asarray(V, float)
    E = np.roll(V, -1, 0) - V
    N = np.c_[E[:, 1], -E[:, 0]]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    b = (N * V).sum(1); ang = np.arctan2(N[:, 1], N[:, 0])
    out, opp = [], set()
    for i, j in itertools.combinations(range(len(N)), 2):
        if np.allclose(N[i], -N[j], atol=1e-12):
            out.append((ang[[i, j]], np.ones(2), b[i] + b[j])); opp.add(frozenset((i, j)))
    for tri in itertools.combinations(range(len(N)), 3):
        if any(frozenset(p) <= frozenset(tri) for p in opp):
            continue
        M = N[list(tri)].T
        lam = np.linalg.svd(M)[2][-1]
        if np.linalg.norm(M @ lam) > 1e-9:
            continue
        lam = lam if lam.sum() > 0 else -lam
        if (lam > 1e-12).all():
            out.append((ang[list(tri)], lam, lam @ b[list(tri)]))
    return out


def F_all(V, r, mirror=False):
    """Array (circuits x orientations) of F_c(r)."""
    rows = []
    for a, lam, rhs in circuits(V):
        rows.append(sum(l * hZ(ai - r, mirror) for ai, l in zip(a, lam)) - rhs)
    return np.array(rows)


def width_side(V):
    """Outward-normal angle of the side realising the minimal width, and that width."""
    V = np.asarray(V, float)
    E = np.roll(V, -1, 0) - V
    N = np.c_[E[:, 1], -E[:, 0]]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    wid = [((N[i] @ V[i]) - V @ N[i]).max() for i in range(len(V))]
    i = int(np.argmin(wid))
    return np.arctan2(N[i, 1], N[i, 0]), wid[i]


def free_arc_normals(V, mirror=False, n=721, tol=1e-9):
    """Arc normals t of Z (degrees) at which Z is free (some circuit strictly escaped) at both width orientations.
    Z escapes the width strip with equality at these orientations, so freeness needs a circuit other than it."""
    nb, w = width_side(V)
    assert abs(w - 1) < 1e-9, f"normalise K to min width 1 (got {w})"
    t = np.r_[np.linspace(*ARC_B, n)[1:-1], np.linspace(*ARC_A, n)[1:-1]]
    good = np.ones(len(t), bool)
    for base in (nb, nb + np.pi):                         # t on one width line, then on the other
        good &= F_all(V, base - t, mirror).max(0) > tol
    return D(t[good])


def corollary_G(b, x1, x2):
    """Trapezoid (0,0),(b,0),(x2,1),(x1,1) with min width 1: does Corollary G (triangle or rectangle) apply?"""
    if x2 - x1 >= np.sqrt(ZETA**2 - 1) - 1e-12:      # w x l rectangle with diagonal >= zeta w (Jones-Schaer)
        return "rectangle"
    # best apex in [x1, x2]: nearest admissible point; check a fine grid (exact enough for a map)
    for x in np.linspace(x1, x2, 401):
        if x <= 0 or x >= b:
            continue
        a, c = np.arctan(1 / x), np.arctan(1 / (b - x))
        if max(a, c) <= TWO_PHI and a + c <= TWO_PSI:
            return "triangle"
    return None


def classify(b, x1, x2):
    V = [(0, 0), (b, 0), (x2, 1), (x1, 1)] if x2 > x1 + 1e-12 else [(0, 0), (b, 0), (x1, 1)]
    g = corollary_G(b, x1, x2)
    nz = len(free_arc_normals(V)) > 0 or len(free_arc_normals(V, mirror=True)) > 0
    return g, nz


if __name__ == "__main__":
    import sys
    # sanity: triangles reproduce Theorem A's arc boundary (max(a, b) <= 2 phi) and nothing else
    for a, c in [(20, 30), (20, 33), (20, 34), (30, 30), (10, 40), (27.5, 27.5)]:
        bx = 1 / np.tan(np.radians(a)) + 1 / np.tan(np.radians(c)); x = 1 / np.tan(np.radians(a))
        print(f"triangle ({a},{c}): free arc normals? {classify(bx, x, x)[1]}")
    V = [(0, 0), (4, 0), (3.6, 1), (3.2, 1)]
    f = free_arc_normals(V)
    print(f"trap_skew: free arc normals {f.min():.2f}..{f.max():.2f} deg ({len(f)} grid points); G: {corollary_G(4, 3.2, 3.6)}")
