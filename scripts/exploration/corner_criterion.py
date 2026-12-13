"""First-order test: does truncating Zalgaller's corner C pay off in triangle T(alpha, beta)?

Zalgaller angles: phi = arcsin(1/6 + 4/3 sin(arcsin(17/64)/3)), tan(psi) = sec(phi)/2.
Corner C: normal cone of half-angle 2*psi centred on the direction opposite the tight width
direction; the width multiplier there is mu = 2 sin(2 psi) (stationarity at C).
A cut with normal nu (offset g from the bisector) and depth d saves s(nu) d of length and lowers
the triangle's escape quantity by l_T(nu) d.  Truncation is profitable iff
max_nu  s(nu) / (mu * l_T(nu)) > 1.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np

PHI = np.arcsin(1/6 + 4/3*np.sin(np.arcsin(17/64)/3))
PSI = np.arctan(1/(2*np.cos(PHI)))
D = 2*PSI                    # half-cone of C
MU = 2*np.sin(2*PSI)


def saving(g):
    """Length saved per unit depth by a cut whose normal is rotated by g from the bisector.
    Edges leave C at directions perpendicular to the cone's boundary normals."""
    na, nb = -D, D                       # boundary normals relative to bisector (bisector = 0)
    nu = np.array([np.cos(g), np.sin(g)])
    ea = np.array([np.cos(na - np.pi/2), np.sin(na - np.pi/2)])   # edge for normal na (going away)
    eb = np.array([np.cos(nb + np.pi/2), np.sin(nb + np.pi/2)])
    sa, sb = 1/(-nu @ ea), 1/(-nu @ eb)
    return sa + sb - np.linalg.norm(sa*ea - sb*eb)


def loss(theta, g):
    """Support loss at relative direction theta (|theta| <= D) per unit depth, cut normal g."""
    if theta >= g:
        return np.sin(D - theta)/np.sin(D - g)
    return np.sin(theta + D)/np.sin(g + D)


def profit(a, b, ng=401):
    """max over cut directions of s/(mu*l_T) for base angles a, b (radians)."""
    p, q = np.sin(b)/np.sin(a+b), np.sin(a)/np.sin(a+b)
    best = 0
    for g in np.linspace(-D + 1e-3, D - 1e-3, ng):
        lT = p*loss(a, g) + q*loss(-b, g)
        best = max(best, saving(g)/(MU*lT))
    return best


if __name__ == "__main__":
    print(f"phi {np.degrees(PHI):.4f}  psi {np.degrees(PSI):.4f}  mu {MU:.5f}  rho* = tan(psi)/2 = {np.tan(PSI)/2:.5f}")
    print("strip check (a=b=0 -> l_T = l_S): max s/(mu l_S) =", round(profit(1e-9, 1e-9), 6))
    for x in (20, 26, 27, 27.5, 27.6, 28, 30):
        print(f"isosceles {x:5.1f}: profit {profit(np.radians(x), np.radians(x)):.5f}")
    # scalene: threshold curve vs w/c level set
    print("\n a     threshold b (profit=1)    w/c there")
    for adeg in (5, 10, 15, 20, 25, 27.555):
        a = np.radians(adeg)
        lo, hi = a, np.pi/2
        # find smallest b >= a with profit > 1 (b up to where base stays longest: b <= (pi - a)/2)
        hi = (np.pi - a)/2
        if profit(a, hi) <= 1:
            print(f"{adeg:5.2f}   none up to b={np.degrees(hi):.2f}  (w/c at end {np.sin(a)*np.sin(hi)/np.sin(a+hi):.5f})")
            continue
        for _ in range(40):
            mid = (lo + hi)/2
            lo, hi = (mid, hi) if profit(a, mid) <= 1 else (lo, mid)
        b = hi
        print(f"{adeg:5.2f}   {np.degrees(b):8.3f}               {np.sin(a)*np.sin(b)/np.sin(a+b):.5f}")
