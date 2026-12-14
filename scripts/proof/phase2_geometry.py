"""Closed-form tilted truncated caliper for Conjecture P (proof notes §14), floating point.

T(a, b) of height 1 (base angles a, b; s = a + b). Frame: B = 0, A = (sec t1, 0), 2 sin t1 = cos s.
Hull of Gamma, CCW by outward normal:
  A        cone [-90, t1]
  arcB     unit circle about B, normals [t1, 90 - s]
  C1       cone [90 - s, 90 + d]          d = a - b
  C2       cone [90 + d, 90 + s]
  arcA     unit circle about A, normals [90 + s, 180 - t1]
  B        cone [180 - t1, 270]
Lines: u(90-s).x = 1 (through T2), u(90+s).(x - A) = 1 (through T2'), cut u(90+d).x = k,
  1 + k = cos a (2 cos b + sec t1 sin b)        (atom equation p C2.u(90+a) + q C1.u(90-b) = 1).
Length = 2 tan t1 + (pi - 2s - 2 t1) + 2 sin s - sec t1 cos s = pi - 2s - 2 t1 + 2 sin s =: L(s).
"""
import numpy as np


def u(t):
    return np.array([np.cos(t), np.sin(t)])


def geometry(a, b):
    s, d = a + b, a - b
    t1 = np.arcsin(np.cos(s) / 2); aa = 1 / np.cos(t1)
    A, B = np.array([aa, 0.0]), np.zeros(2)
    k = np.cos(a) * (2 * np.cos(b) + aa * np.sin(b)) - 1
    def meet(n1, h1, n2, h2):
        return np.linalg.solve(np.array([n1, n2]), [h1, h2])
    nC = u(np.pi / 2 + d)
    C1 = meet(u(np.pi / 2 - s), 1.0, nC, k)
    C2 = meet(u(np.pi / 2 + s), 1 + A @ u(np.pi / 2 + s), nC, k)
    return dict(s=s, d=d, t1=t1, A=A, B=B, C1=C1, C2=C2, k=k,
                T1=u(t1), T2=u(np.pi / 2 - s), T1m=A + u(np.pi - t1), T2m=A + u(np.pi / 2 + s))


def L_of(s):
    t1 = np.arcsin(np.cos(s) / 2); return np.pi - 2 * s - 2 * t1 + 2 * np.sin(s)


def polyline(G, n=2000):
    th = np.linspace(G["t1"], np.pi / 2 - G["s"], n)
    arcB = np.c_[np.cos(th), np.sin(th)]
    th2 = np.linspace(np.pi / 2 + G["s"], np.pi - G["t1"], n)
    arcA = G["A"] + np.c_[np.cos(th2), np.sin(th2)]
    return np.vstack([G["A"], arcB, G["C1"], G["C2"], arcA, G["B"]])


def F(G, a, b, th):
    """escape sum h(th) + p h(th + pi + a) + q h(th + pi - b) using the exact support function of Gamma."""
    s = a + b; p, q = np.sin(b) / np.sin(s), np.sin(a) / np.sin(s)
    P = polyline(G, 3000)
    def h(t):
        return (np.c_[np.cos(t), np.sin(t)] @ P.T).max(1)
    return h(th) + p * h(th + np.pi + a) + q * h(th + np.pi - b)


if __name__ == "__main__":
    D = np.radians
    for ad, bd in [(28.5, 28.5), (30.5, 26.5), (31.3, 25.7), (29.0, 29.0), (25.0, 31.0), (29.6, 29.6)]:
        a, b = D(ad), D(bd); G = geometry(a, b)
        P = polyline(G, 20000); ln = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
        th = np.linspace(-np.pi / 2, 1.5 * np.pi, 20001)
        m = F(G, a, b, th) - 1
        r1 = np.linalg.norm(G["C1"] - G["T2"]); r2 = np.linalg.norm(G["C2"] - G["T2m"]); c = np.linalg.norm(G["C2"] - G["C1"])
        print(f"({ad},{bd}) len {ln:.8f} L {L_of(a+b):.8f}  segs {r1:.4f} {c:.4f} {r2:.4f}  min margin {m.min():+.2e}")
