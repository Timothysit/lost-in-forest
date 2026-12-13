"""Direct check that the chord-cut Zalgaller curve escapes the skew trapezoid (0,0),(4,0),(3.6,1),(3.2,1) (proof §11)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from lif.zalgaller import phi, psi, ZETA
D = np.degrees; u = lambda s: np.c_[np.cos(s), np.sin(s)]
A = np.array([1/np.cos(phi), 0.0]); B = np.zeros(2); C = np.array([np.tan(psi), 1.0])
def arc_h(s, c, a, b):
    s = np.asarray(s); inside = np.mod(s - a, 2*np.pi) <= (b - a)
    ends = np.maximum(u(s) @ (c + u(np.array([a]))[0]), u(s) @ (c + u(np.array([b]))[0]))
    return np.where(inside, u(s) @ c + 1, ends)
def h(s, eps):
    s = np.atleast_1d(s)
    pts = np.array([A, B, C, u(np.array([phi]))[0], u(np.array([phi + eps]))[0]])
    v = (u(s) @ pts.T).max(1)
    v = np.maximum(v, arc_h(s, B, phi + eps, np.pi/2 - 2*psi))
    v = np.maximum(v, arc_h(s, A, np.pi/2 + 2*psi, np.pi - phi))
    return v
a1, b1 = np.arctan(1/3.2), np.arctan(1/0.4); H1 = 4/(3.2+0.4)
p, q = np.sin(b1)/np.sin(a1+b1), np.sin(a1)/np.sin(a1+b1)
s = np.radians(np.arange(0, 360, 0.0005))
for eps_deg in [0.0, 1.0, 2.0, 3.0, 4.0]:
    e = np.radians(eps_deg)
    FS = h(s, e) + h(s+np.pi, e) - 1
    FT = h(s, e) + p*h(s+np.pi+a1, e) + q*h(s+np.pi-b1, e) - H1
    m = np.maximum(FS, FT)
    saved = e - 2*np.sin(e/2)
    print(f"eps {eps_deg:.1f} deg: min over orientations of max(F_strip, F_T1) = {m.min():+.3e} at {D(s[m.argmin()]):.3f}; "
          f"length saved {saved:.3e} (ratio {1 - saved/ZETA:.7f})")
