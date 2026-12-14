"""Step 3 of §14 for scalene T(a, b) with s = a + b >= 2 psi (height 1).

Lower bound (convex paths): the angular ledger of nu_s (unit density on [t1, 90-s] and mirror, atom 2 sin s,
2 sin t1 = cos s) on T(a, b). Exact identity: after the first corner atom the state is u(180 + a - b), a unit vector.
Upper bound: the tilted truncated caliper - the arcs and tangent segments of the isosceles caliper for s, with the
corner cut in direction u(a - b) (reversed); its offset is found by a 1-D search on the escape length.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from scipy.optimize import minimize_scalar
from lif.escape import polygon, escape_length, length
from truncated_ledger import angular_ledger_ab

D = np.radians


def L_of(s):
    return np.pi - 2 * s - 2 * np.arcsin(np.cos(s) / 2) + 2 * np.sin(s)


def t1_of(s):
    return np.arcsin(np.cos(s) / 2)


def tri(a, b):
    ka, kb = 1 / np.tan(a), 1 / np.tan(b)
    return polygon([(0, 0), (ka + kb, 0), (ka, 1)])


def caliper(s, tilt, off, n_arc=400):
    """B = 0, A = (sec t1, 0); arc about B with normals [t1, 90 - s], arc about A mirrored; tangent lines
    l1: T2 + r(-cos s, sin s), l2: T2' + r(-cos s, -sin s) traversed backwards; cut of direction (-cos tilt, -sin tilt)
    through the point (xm, ym + off) on the symmetry axis, ym = height where l1 meets the axis."""
    t1 = t1_of(s); a = 1 / np.cos(t1)
    th = np.linspace(t1, np.pi / 2 - s, n_arc)
    arcB = np.c_[np.cos(th), np.sin(th)]
    arcA = np.c_[a - np.cos(th), np.sin(th)][::-1]
    T2, T2m = arcB[-1], arcA[0]
    d1 = np.array([-np.cos(s), np.sin(s)]); d2 = np.array([-np.cos(s), -np.sin(s)])
    xm = a / 2
    ym = T2[1] + (xm - T2[0]) / d1[0] * d1[1]
    Pm = np.array([xm, ym + off]); e = np.array([-np.cos(tilt), -np.sin(tilt)])
    def meet(P0, d):                                   # P0 + r d = Pm + k e
        r, k = np.linalg.solve(np.c_[d, -e], Pm - P0); return P0 + r * d
    C1 = meet(T2, d1); C2 = meet(T2m, -d2)
    # path: from A side? order: start at (a,0) tangent to arcB? Zalgaller: A -> T1 (on arc about B) -> ... -> B
    A0 = np.array([a, 0.0]); B0 = np.array([0.0, 0.0])
    return np.vstack([A0, arcB, C1, C2, arcA, B0])


def upper(a, b):
    s = a + b; F = tri(a, b)
    f = lambda off: escape_length(caliper(s, a - b, off), F, M=40000)
    r = minimize_scalar(f, bounds=(-0.4, 0.05), method="bounded", options=dict(xatol=1e-7))
    P = caliper(s, a - b, r.x, n_arc=600)
    return escape_length(P, F, M=100000), r.x


def job(ab):
    a, b = ab
    m, _ = angular_ledger_ab(D(a), D(b), n_arc=1500, nf=201)
    U, off = upper(D(a), D(b))
    s = D(a + b)
    return a, b, np.degrees(2 * t1_of(s)), m, L_of(s), U


if __name__ == "__main__":
    jobs = []
    for sd in [56.0, 57.0, 58.0, 59.0, 59.2]:
        c = np.degrees(2 * t1_of(D(sd)))
        for a in sorted({sd / 2, sd / 2 + 1.0, c - 0.3, c + 0.3}):
            if a >= sd / 2: jobs.append((a, sd - a))
    with Pool(3) as p:
        print("  a       b      2t1(s)   ledger max   L(s)       upper bound (tilted caliper)   (upper-L)/L")
        for a, b, c, m, L, U in p.imap(job, jobs):
            print(f"{a:7.3f} {b:7.3f}  {c:7.3f}   {m:.7f}   {L:.7f}   {U:.7f}   {(U - L) / L:+.1e}", flush=True)
