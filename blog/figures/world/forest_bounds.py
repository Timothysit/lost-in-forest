"""Escape-walk bounds for real forest outlines (OpenStreetMap), in km.

For any forest shape F (convex or not), with E(F) the length of the shortest guaranteed escape walk:
  lower:  E >= 2 r, r = radius of the largest disc inside F
          (a walk of length L stays within L/2 of its midpoint, so it fits in that disc if L < 2r)
  upper:  E <= diameter of F       (a straight walk longer than that can't fit anywhere)
          E <= zeta * width of F   (Zalgaller's walk escapes the narrowest strip that holds F)
A forest in several pieces: you are inside one of them, so E is the largest over the pieces.
Holes (clearings) are filled in. Outlines are protected-area or forest boundaries as mapped in OSM.
"""
import json
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from matplotlib.path import Path as MPath

ZETA = 2.27829164
HERE = Path(__file__).parent


def project(lonlat, lat0, lon0):
    R = 6371.0088
    lon, lat = np.radians(lonlat[:, 0] - lon0), np.radians(lonlat[:, 1])
    return np.c_[R * np.cos(np.radians(lat0)) * lon, R * (lat - np.radians(lat0))]


def outer_rings(geo):
    polys = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
    return [np.array(p[0], float) for p in polys]


def diameter_width(P):
    H = P[ConvexHull(P).vertices]
    d2 = ((H[:, None] - H[None]) ** 2).sum(-1)
    i, j = np.unravel_index(d2.argmax(), d2.shape)
    best = (np.inf, None)
    for k in range(len(H)):            # width: the narrowest strip has one side along a hull edge
        a, b = H[k], H[(k + 1) % len(H)]
        n = np.array([a[1] - b[1], b[0] - a[0]]); n /= np.linalg.norm(n)
        proj = H @ n
        w = proj.max() - proj.min()
        if w < best[0]: best = (w, n, proj.min(), proj.max())
    return np.sqrt(d2[i, j]), (H[i], H[j]), best


def seg_dist(X, A, B):
    """Distance from each point of X to the polyline edges A[k]-B[k]."""
    AB = B - A; L2 = (AB ** 2).sum(1); L2[L2 == 0] = 1e-12
    t = np.clip(((X[:, None] - A[None]) * AB[None]).sum(-1) / L2[None], 0, 1)
    C = A[None] + t[..., None] * AB[None]
    return np.sqrt(((X[:, None] - C) ** 2).sum(-1)).min(1)


def inradius(P):
    path, A, B = MPath(P), P[:-1], P[1:]
    lo, hi = P.min(0), P.max(0)
    best = (0, None)
    g = np.stack(np.meshgrid(np.linspace(lo[0], hi[0], 90), np.linspace(lo[1], hi[1], 90)), -1).reshape(-1, 2)
    step = (hi - lo).max() / 90
    for _ in range(6):                 # coarse grid, then refine around the best few points
        g = g[path.contains_points(g)]
        if len(g) == 0: break
        d = seg_dist(g, A, B)
        top = g[np.argsort(-d)[:8]]
        if d.max() > best[0]: best = (d.max(), g[d.argmax()])
        step /= 4
        off = np.stack(np.meshgrid(np.linspace(-4, 4, 9), np.linspace(-4, 4, 9)), -1).reshape(-1, 2) * step
        g = (top[:, None] + off[None]).reshape(-1, 2)
    return best


def analyse(geo):
    rings = outer_rings(geo)
    allp = np.vstack(rings)
    lon0, lat0 = allp[:, 0].mean(), allp[:, 1].mean()
    pieces = []
    for ring in rings:
        P = project(ring, lat0, lon0)
        area = 0.5 * abs(np.dot(P[:-1, 0], P[1:, 1]) - np.dot(P[1:, 0], P[:-1, 1]))
        if len(P) < 4: continue
        D, dseg, (w, n, a, b) = diameter_width(P)
        r, c = inradius(P)
        pieces.append(dict(P=P, area=area, D=D, dseg=dseg, w=w, n=n, wa=a, wb=b, r=r, c=c))
    lo = max(2 * p["r"] for p in pieces)
    hi = max(min(p["D"], ZETA * p["w"]) for p in pieces)
    return pieces, lo, hi


if __name__ == "__main__":
    data = json.loads((HERE / "osm_forests.json").read_text())
    for k, v in data.items():
        pieces, lo, hi = analyse(v["geojson"])
        big = max(pieces, key=lambda p: p["area"])
        print(f'{k:12s} pieces={len(pieces):3d} area={sum(p["area"] for p in pieces):8.1f} km2  '
              f'D={big["D"]:6.2f} w={big["w"]:6.2f} 2r={2*big["r"]:5.2f}   E in [{lo:.2f}, {hi:.2f}] km')
