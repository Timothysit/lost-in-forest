"""Exact Zalgaller strip curve (width 1) and the exact local-optimality region for triangles.

Geometry (B at origin, A on the +x axis):
  |AB| = sec(phi), |AC| = |BC| = sec(psi), C = (tan psi, 1) at height 1 over AB.
  A --(tangent, length tan phi)--> unit arc about B from angle phi to 90-2psi
    --(tangent, length tan psi)--> C --> mirror image --> B.
Normal cones (outward normals, measured from direction BA, CCW towards C):
  B : [180-phi, 270]           (width 90+phi)
  B-centred arc, normals at B : [180+phi, 270-2psi]
  => slack 2*phi on one side and 2*psi on the other.
  C : width 4*psi, centred on the AB normal.
"""
import numpy as np

phi = np.arcsin(1/6 + 4/3*np.sin(np.arcsin(17/64)/3))
psi = np.arctan(1/(2*np.cos(phi)))
ZETA = 2*(np.pi/2 - phi - 2*psi + np.tan(phi) + np.tan(psi))
THETA_CORNER = 2*psi          # alpha + beta <= 2 psi   (corner truncation)
THETA_ARC = 2*phi             # max(alpha, beta) <= 2 phi (endpoint cone vs arc)


def _seg(P, Q, n):
    s = np.linspace(0, 1, n + 1)[:-1, None]
    return P + s * (Q - P)


def curve(n_arc=200, n_seg=1, circumscribed=False):
    """Polyline of the exact curve: n_arc points per arc, each straight piece cut into n_seg.
    circumscribed=True puts interior arc vertices at radius sec(dtheta/2), so chords never sag inside the
    arc and every arc width constraint holds with ratio >= 1 (no artificial slack elsewhere)."""
    A = np.array([1/np.cos(phi), 0.0])
    C = np.array([np.tan(psi), 1.0])
    th = np.linspace(phi, np.pi/2 - 2*psi, n_arc)
    arc = np.c_[np.cos(th), np.sin(th)]
    if circumscribed:
        arc /= np.cos((th[1] - th[0]) / 2)
    half = np.vstack([_seg(A, arc[0], n_seg), arc[:-1], _seg(arc[-1], C, n_seg), C])  # A -> arc about B -> C
    mirror = half[::-1].copy(); mirror[:, 0] = A[0] - mirror[:, 0]  # C -> arc about A -> B
    return np.vstack([half, mirror[1:]])


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from escape import strip, margin_ratio, length
    P = curve(400)
    print(f"phi={np.degrees(phi):.6f}  psi={np.degrees(psi):.6f}  zeta={ZETA:.11f}")
    print(f"2psi={np.degrees(THETA_CORNER):.6f}  2phi={np.degrees(THETA_ARC):.6f}")
    print(f"polyline length {length(P):.9f}, strip margin ratio {margin_ratio(P, strip(1.0), M=400000)[0]:.9f}")
    print("|T2C| - tan psi =", np.hypot(*(curve(2)[2] - curve(2)[3])) - np.tan(psi))
