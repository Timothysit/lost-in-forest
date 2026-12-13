"""Corner-boundary sharpness (Proposition C): first-order witness from the ledger state X, and an end-to-end check.

Zalgaller frame (w = 1): B = 0, A = (sec phi, 0), C = (tan psi, 1); d1 = (-cos2psi, sin2psi) (direction T2 -> C),
d2 = (-cos2psi, -sin2psi) (direction C -> T2'), mu = 2 sin 2psi.
X = d1 - q mu u_{90-beta} = lam1 d1 + lam2 d2 with lam1, lam2 > 0.
Deformation: C -> C1 = C + d v1, C2 = C + d v2 with v1 = -lam1 d1 + w e_y, v2 = lam2 d2 + w e_y,
w = p lam2 sin(2psi - alpha) + q lam1 sin(2psi - beta) + eta.
First-order length change: d (|X| - |X|^2 + mu eta)  (negative iff |X| > 1, for small eta).
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # repo root
import numpy as np
from lif.zalgaller import phi, psi, curve, ZETA

D = np.pi / 180
c2, s2 = np.cos(2 * psi), np.sin(2 * psi)
d1 = np.array([-c2, s2]); d2 = np.array([-c2, -s2]); mu = 2 * s2
C = np.array([np.tan(psi), 1.0])
u = lambda th: np.stack([np.cos(th), np.sin(th)], -1)


def witness(a, b, eta_frac=0.25):
    p, q = np.sin(b) / np.sin(a + b), np.sin(a) / np.sin(a + b)
    X = d1 - q * mu * u(np.pi / 2 - b)
    lam = np.linalg.solve(np.c_[d1, d2], X)
    nX = np.linalg.norm(X)
    gain = nX * (nX - 1)                                   # first-order length saving per unit d (eta = 0)
    eta = eta_frac * gain / mu
    w = p * lam[1] * np.sin(2 * psi - a) + q * lam[0] * np.sin(2 * psi - b) + eta
    v1 = -lam[0] * d1 + np.array([0, w]); v2 = lam[1] * d2 + np.array([0, w])
    return dict(p=p, q=q, X=X, nX=nX, lam=lam, w=w, eta=eta, v1=v1, v2=v2,
                dL1=-(gain - mu * eta))                    # first-order dL/d


def deform(P, d, W):
    ic = len(P) // 2
    assert np.allclose(P[ic], C)
    return np.vstack([P[:ic], C + d * W["v1"], C + d * W["v2"], P[ic + 1:]])


def Fmin(P, a, b, M=200000, chunk=4000):
    p, q = np.sin(b) / np.sin(a + b), np.sin(a) / np.sin(a + b)
    t = np.linspace(0, 2 * np.pi, M, endpoint=False)
    h = lambda x: (u(x) @ P.T).max(1)
    return min((h(tc) + p * h(tc + np.pi + a) + q * h(tc + np.pi - b)).min() for tc in np.array_split(t, M // chunk))


if __name__ == "__main__":
    S2 = 2 * np.degrees(psi); A2 = 2 * np.degrees(phi)
    print("ledger identity check (|X| = 1 on the boundary):")
    for a in (22.0, 25.0, S2 / 2, 30.0, 33.0):
        print(f"  alpha={a:.3f} beta={S2 - a:.3f}: |X| = {witness(a * D, (S2 - a) * D)['nX']:.12f}")
    P0 = curve(1500, 1, circumscribed=True)
    L0 = np.linalg.norm(np.diff(P0, axis=0), axis=1).sum()
    print(f"\nend-to-end: base polyline length {L0:.9f}")
    for a_deg, b_deg in [(28.5, 28.5), (27.8, 27.8), (25, 31), (23, 33), (30, 30), (32, 32)]:
        a, b = a_deg * D, b_deg * D
        W = witness(a, b)
        base = Fmin(P0, a, b)
        out = []
        for d in (1e-2, 3e-3, 1e-3):
            Pd = deform(P0, d, W)
            Ld = np.linalg.norm(np.diff(Pd, axis=0), axis=1).sum()
            out.append(f"d={d:g}: minF-1={Fmin(Pd, a, b) - 1:+.2e} dL={Ld - L0:+.2e} (1st order {W['dL1'] * d:+.2e})")
        print(f"T({a_deg},{b_deg}) sum-2psi={a_deg + b_deg - S2:+.2f} |X|={W['nX']:.5f} lam={np.round(W['lam'], 4)}"
              f" base minF-1={base - 1:+.1e}\n    " + "\n    ".join(out))
