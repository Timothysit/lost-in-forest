"""Randomised check of the self-contained Λ-configuration proof for standard paths (proof_thin_triangles.md §7).

For random strictly convex polygons and random deque orders starting at vertex 0 with first step to vertex 1:
  * build E_{-1} = e_0, the gaps E_0..E_{K-1} sorted by the time of their earlier endpoint, E_K = last link;
  * check: the E's alternate between the upper chain (edges e_0..e_{j-1}) and the lower chain (e_j..e_m);
           upper angles increase and lower angles decrease along the list;
           arch(E_i) = vertices strictly between E_{i-1} and E_{i+1} on the opposite chain (so its cones fill
           [theta(E_{i-1}), theta(E_{i+1})] up to orientation);
  * run the crossing argument (a = theta + pi on upper edges, b = theta on lower edges) and check that the gap it
    selects is a Λ-gap: some arch vertex's normal cone contains theta(gap) + pi (mod 2pi);
  * brute force: some Λ-gap exists.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
rng = np.random.default_rng(0)


def random_polygon(n):
    while True:
        ang = np.sort(rng.uniform(0, 2 * np.pi, n))
        r = rng.uniform(0.5, 1.5, 2)
        P = np.c_[r[0] * np.cos(ang), r[1] * np.sin(ang)]
        P = P @ np.array([[1, rng.normal() * .3], [0, 1]])          # shear: generic convex polygon
        E = np.roll(P, -1, 0) - P
        cr = E[:, 0] * np.roll(E, -1, 0)[:, 1] - E[:, 1] * np.roll(E, -1, 0)[:, 0]
        if np.all(cr > 1e-9):
            return P


def check(n):
    P = random_polygon(n); m = n - 1
    # deque path from 0, first step to 1
    lo, hi, path = 1, m, [0]
    for k in range(m):
        take_lo = (k == 0) or (rng.random() < 0.5)
        if take_lo: path.append(lo); lo += 1
        else: path.append(hi); hi -= 1
    t = {v: i for i, v in enumerate(path)}
    j = path[-1]
    E = np.roll(P, -1, 0) - P
    th = np.unwrap(np.arctan2(E[:, 1], E[:, 0]) - np.pi / 2)        # increasing lift of outward normals
    assert np.all(np.diff(th) > 0) and th[-1] < th[0] + 2 * np.pi
    edge = lambda k: (k, (k + 1) % n)
    consecutive = lambda u, v: abs(t[u] - t[v]) == 1
    gaps = [k for k in range(n) if not consecutive(*edge(k))]
    upper = lambda k: k < j                                         # e_0..e_{j-1} upper, e_j..e_m lower
    gaps.sort(key=lambda k: min(t[edge(k)[0]], t[edge(k)[1]]))
    last_link = [k for k in range(n) if set(edge(k)) == {path[-2], path[-1]}][0]
    Es = [0] + gaps + [last_link]                                   # E_{-1}, E_0..E_{K-1}, E_K
    K = len(gaps)
    # alternation and monotonicity
    sides = [upper(k) for k in Es]
    assert all(sides[i] != sides[i + 1] for i in range(len(Es) - 1)), (path, Es, sides)
    up_th = [th[k] for k in Es if upper(k)]; lo_th = [th[k] for k in Es if not upper(k)]
    assert np.all(np.diff(up_th) > 0) and np.all(np.diff(lo_th) < 0)
    # arch = vertices between neighbours on the opposite chain; cones fill the neighbour interval
    def arch(k):
        a, b = edge(k); F, T = (a, b) if t[a] < t[b] else (b, a)
        return F, T, [v for v in range(n) if t[F] < t[v] < t[T]]
    cone = lambda v: (th[v - 1] - (2 * np.pi if v == 0 else 0), th[v])
    for i in range(1, K + 1):
        F, T, A = arch(Es[i])
        lo_e, hi_e = sorted([Es[i - 1], Es[i + 1]], key=lambda k: th[k])
        between = sorted(range(lo_e + 1, hi_e + 1))                 # vertices strictly between those two edges
        assert sorted(A) == between, (path, Es[i], A, between)
    # crossing argument
    c = [th[k] + np.pi if upper(k) else th[k] for k in Es]
    is_a = sides
    def a_below_b(p):                                               # pair (c[p-1], c[p]) in list positions
        x, y = c[p - 1], c[p]
        a, b = (x, y) if is_a[p - 1] else (y, x)
        return a < b
    assert a_below_b(1) and not a_below_b(len(Es) - 1)
    pstar = next(p for p in range(1, len(Es)) if not a_below_b(p))
    gap = Es[pstar - 1]
    def is_lambda(k):
        F, T, A = arch(k)
        target = th[k] + np.pi
        return any(((target - cone(v)[0]) % (2 * np.pi)) <= (cone(v)[1] - cone(v)[0]) + 1e-12 for v in A)
    assert pstar - 1 >= 1 and pstar - 1 <= K
    assert is_lambda(gap), (path, gap)
    assert any(is_lambda(k) for k in gaps)
    # frontier argument (the proof formalised in lean/LeanCert/Lambda.lean): f = th[l-1] + pi - th[r] over time
    l, r = 1, m
    found = None
    for s_ in range(1, m + 1):
        v = path[s_]
        f_old = th[l - 1] + np.pi - th[r]
        assert f_old < 0
        if v == l: l += 1
        else: assert v == r; r -= 1
        if l > r: break
        if th[l - 1] + np.pi - th[r] >= 0:
            found = (v, r if v == l - 1 else l - 1); break
    assert found is not None
    M, g = found
    F, T, A = arch(g)
    assert M in A and is_lambda(g), (path, found)
    return K


counts = {}
for trial in range(20000):
    n = int(rng.integers(3, 12))
    K = check(n)
    counts[n] = counts.get(n, 0) + 1
print("all checks passed;", sum(counts.values()), "random (polygon, deque path) pairs, n = 3..11")
