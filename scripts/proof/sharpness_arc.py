"""Numerical check of Proposition S (sharpness of the arc boundary max(alpha, beta) <= 2 phi).

For 0 < alpha < 2phi < beta < 90 - phi, cutting the B-arc piece with normals in (phi, phi + eps) by its chord gives a
strictly shorter escape path for T(alpha, beta) (width 1). Checks:
  (1) the gain lemma  T1'.u_theta - B.u_theta = tan(phi) sin(delta)  for theta = 180 - phi - delta;
  (2) the three slack bounds against the exact constraint function of Zalgaller's curve;
  (3) the cut curve escapes (min_t F >= 1) and is shorter.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from lif.zalgaller import phi, psi, curve, ZETA

D = np.pi / 180
A = np.array([1 / np.cos(phi), 0.0]); B = np.zeros(2); C = np.array([np.tan(psi), 1.0])
T1p = A + np.array([np.cos(np.pi - phi), np.sin(np.pi - phi)])          # end of the A-arc (tangent point)
u = lambda th: np.stack([np.cos(th), np.sin(th)], -1)

# (1) gain lemma
d = np.linspace(0.001, 1.5, 200)
th = np.pi - phi - d
print("gain lemma max error:", np.abs(u(th) @ T1p - u(th) @ B - np.tan(phi) * np.sin(d)).max())


def Fmin(P, a, b, M=200000, chunk=4000):
    """min over a grid of t of the escape constraint (chunked to bound memory)."""
    p, q = np.sin(b) / np.sin(a + b), np.sin(a) / np.sin(a + b)
    t = np.linspace(0, 2 * np.pi, M, endpoint=False)
    h = lambda x: (u(x) @ P.T).max(1)
    return min((h(tc) + p * h(tc + np.pi + a) + q * h(tc + np.pi - b)).min()
               for tc in np.array_split(t, M // chunk))


def cut(P, eps, n_arc):
    """Remove the circumscribed-polyline B-arc vertices whose normals lie in (phi, phi+eps)."""
    th = np.linspace(phi, np.pi / 2 - 2 * psi, n_arc)
    drop = np.flatnonzero((th > phi + 1e-12) & (th < phi + eps - 1e-12)) + 1   # +1: index 0 is A
    return np.delete(P, drop, axis=0)


n_arc = 1500
P0 = curve(n_arc, 1, circumscribed=True)
L0 = np.linalg.norm(np.diff(P0, axis=0), axis=1).sum()
print(f"polyline length {L0:.9f} (zeta {ZETA:.9f})")
for a_deg, b_deg in [(10, 2 * np.degrees(phi) + 1), (25, 2 * np.degrees(phi) + 0.5), (1, 36), (30, 40), (15, 70)]:
    a, b = a_deg * D, b_deg * D
    p, q = np.sin(b) / np.sin(a + b), np.sin(a) / np.sin(a + b)
    eps = 0.4 * min(a, b - 2 * phi, np.pi / 2 - phi - b)
    s1 = q * np.tan(phi) * np.sin(b - 2 * phi - eps)
    s2 = min(np.cos(phi - a + eps), np.cos(phi - a)) / np.cos(phi) - 1
    s3 = min(np.sin(phi + b + psi), np.sin(phi + b + eps + psi)) / np.cos(psi) - 1
    sag = (1 + p + q) * (1 - np.cos(eps / 2))
    Pc = cut(P0, eps, n_arc)
    Lc = np.linalg.norm(np.diff(Pc, axis=0), axis=1).sum()
    print(f"T({a_deg:.2f},{b_deg:.2f}) eps={np.degrees(eps):.3f}deg  slack bounds {s1:.2e} {s2:.2e} {s3:.2e} vs sag "
          f"{sag:.1e} | original minF {Fmin(P0, a, b):.8f}  cut minF {Fmin(Pc, a, b):.8f}  length saved {L0 - Lc:.2e}"
          f" (predicted {eps - 2*np.sin(eps/2):.2e})")
