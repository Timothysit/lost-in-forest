"""Is the truncated caliper still optimal past g* = 29.62 deg?  Analogue of Proposition S: replace the end of each arc
(normals [t1, t1 + eps], and its mirror) by its chord, rescale to escape, and compare lengths with L(s)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proof"))
import numpy as np
from phase2_geometry import geometry, L_of

D = np.radians


def curve(G, eps=0.0, n=6000):
    t1, s, A = G["t1"], G["s"], G["A"]
    th = np.linspace(t1 + eps, np.pi / 2 - s, n)
    arcB = np.c_[np.cos(th), np.sin(th)]
    th2 = np.linspace(np.pi / 2 + s, np.pi - t1 - eps, n)
    arcA = A + np.c_[np.cos(th2), np.sin(th2)]
    # start: A, then (if eps > 0) the chord from T1 = u(t1) to u(t1 + eps), i.e. keep T1 as a vertex
    start = [A, np.array([np.cos(t1), np.sin(t1)])] if eps > 0 else [A]
    end = [A + np.array([np.cos(np.pi - t1), np.sin(np.pi - t1)]), G["B"]] if eps > 0 else [G["B"]]
    return np.vstack(start + [arcB, G["C1"], G["C2"], arcA] + end)


def escape_ratio(P, a, b, M=400000):
    """min over theta of F(theta) = h(th) + p h(th+pi+a) + q h(th+pi-b) (height-1 triangle); >= 1 iff escapes."""
    s = a + b; p, q = np.sin(b) / np.sin(s), np.sin(a) / np.sin(s)
    th = np.linspace(0, 2 * np.pi, M, endpoint=False)
    out = np.full(M, np.inf)
    def h(t):
        r = np.full(len(t), -np.inf)
        for k in range(0, len(P), 2000):
            r = np.maximum(r, (np.c_[np.cos(t), np.sin(t)] @ P[k:k + 2000].T).max(1))
        return r
    for j in range(0, M, 50000):
        t = th[j:j + 50000]
        out[j:j + 50000] = h(t) + p * h(t + np.pi + a) + q * h(t + np.pi - b)
    return out.min()


def length(P):
    return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


if __name__ == "__main__":
    print(" g      2t1-g   L(2g)       eps    len(cut)    escape ratio   len/ratio - L    (negative = shorter escape path)")
    for gd in [29.0, 29.5, 30.0, 30.5]:
        a = b = D(gd); G = geometry(a, b); L = L_of(a + b)
        P0 = curve(G); r0 = escape_ratio(P0, a, b)
        for ed in [1.0, 2.0, 3.0]:
            P = curve(G, D(ed)); r = escape_ratio(P, a, b)
            print(f"{gd:5.1f}  {np.degrees(2 * G['t1']) - gd:+6.2f}  {L:.7f}  {ed:4.1f}  {length(P):.7f}  {r:.9f}  "
                  f"{length(P) / min(r, 1) - L:+.2e}   (uncut: ratio {r0:.9f}, len {length(P0) - L:+.1e})", flush=True)
