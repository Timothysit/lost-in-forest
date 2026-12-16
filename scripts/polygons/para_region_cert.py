"""Parallelogram region certificate (§17, extension of Theorem Q): para_bnb_cert.py on boxes theta in [t0, t1] (inside
one grid cell [m D, (m+1) D]), L in [L0, L1]. For rho in U the condition W(90 + rho + theta) >= h2 is replaced by the
implied linear constraint a(x0) W_j + b(x1) W_{j+1} >= L0 sin(t0)  (x = theta - m D, a(x) = sin(D - x)/sin D,
b(x) = sin x / sin D, W sublinear, W >= 0; valid for every (theta, L) in the box since t1 <= 90 deg).
Usage: python para_region_cert.py  (map over theta in [40, 80], L in [1.6, 3.6], adaptive splitting)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, time, math
from multiprocessing import Pool
from flint import arb
import para_bnb_cert as C
from para_bnb_cert import CertProblem, PI, ZETA_UP

DSTEP = 5.0


class BoxProblem(CertProblem):
    def __init__(self, t0, t1, L0, L1, D_d=DSTEP):
        m = int(math.floor(t0 / D_d + 1e-12))
        assert t1 <= (m + 1) * D_d + 1e-12, "theta box must lie in one grid cell"
        super().__init__(m * D_d, L0, D_d)                 # kth = m; h2 replaced below
        D = arb(D_d) * PI / 180
        x0 = (arb(t0) - m * arb(D_d)) * PI / 180; x1 = (arb(t1) - m * arb(D_d)) * PI / 180
        self.aA = (D - x0).sin() / D.sin(); self.aB = x1.sin() / D.sin()
        self.ah2 = arb(repr(L0)) * (arb(t0) * PI / 180).sin()   # arb from the decimal string: exact 2.2, not float(2.2)

    def a_rows(self, state):
        N, M = self.N, self.M
        rows = []
        for j in range(N):
            rows.append(({(j - 1) % N: -1 / self.asinD, (j + 1) % N: -1 / self.asinD, j: 2 * self.acosD / self.asinD}, arb(0)))
        for r, inU in state.items():
            k = self.wk(r)
            if inU:
                rows.append(({k: arb(1), k + M: arb(1)}, arb(1)))
                k1 = (k + self.kth) % M; k2 = (k1 + 1) % M
                row = {}
                for kk, coef in ((k1, self.aA), (k2, self.aB)):
                    for jj in (kk, kk + M): row[jj] = row.get(jj, arb(0)) - coef
                rows.append((row, -self.ah2))
            else:
                rows.append(({k: arb(-1), k + M: arb(-1)}, arb(-1)))
        A = np.zeros((len(rows), N)); b = np.zeros(len(rows))
        for i, (row, rhs) in enumerate(rows):
            for j, v in row.items(): A[i, j] += float(v.mid())
            b[i] = float(rhs.mid())
        return rows, A, b


MAXNODES = 3000


def job(box):
    t0, t1, L0, L1 = box
    if L0 * math.sin(math.radians(t0)) < 1: return box, False, "h2 < 1 (width not 1)"
    P = BoxProblem(t0, t1, L0, L1)
    nodes, leaves, worst, dt = C.bnb_cert(P, maxnodes=MAXNODES)
    return box, not leaves, f"{nodes} nodes, worst {worst:.4f}" if not leaves else f"{nodes} nodes, {len(leaves)} leaves"


def L_low(t):
    return (2.8 if t < 42.5 else 2.6 if t < 47.5 else 2.4 if t < 55 else 2.2 if t < 67.5 else 2.0 if t < 72.5
            else 2.2)


def L_high(t1):                                    # Cor. G' boundary at the box's smaller theta end... use t1 (larger cot at smaller t)
    return 2.047 + 1 / math.tan(math.radians(t1))


def region_job(box):
    """adaptive: split in L, then theta, down to minimum sizes; returns list of (box, ok, info)."""
    out, todo = [], [box]
    while todo:
        b = todo.pop(); r = job(b)
        if r[1]: out.append(r); continue
        t0, t1, L0, L1 = b
        if L1 - L0 > 0.0126: Lm = (L0 + L1) / 2; todo += [(t0, t1, L0, Lm), (t0, t1, Lm, L1)]
        elif t1 - t0 > 0.0626: tm = (t0 + t1) / 2; todo += [(t0, tm, L0, L1), (tm, t1, L0, L1)]
        else: out.append(r)
    return out


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "region":
    MAXNODES = 1500
    boxes = []
    for t in np.arange(45, 72.5 - 1e-9, 0.25):
        L = L_low(t)
        while L < L_high(t + 0.25) + 1e-9:
            boxes.append((t, t + 0.25, L, L + 0.1)); L += 0.1
    t_start = time.time(); bad = []; n = 0
    with Pool(3) as p:
        for res in p.imap_unordered(region_job, boxes):
            for box, good, info in res:
                n += 1
                if not good: bad.append((box, info)); print("FAILED", box, info, flush=True)
    print(f"region 45 <= theta <= 72.5, L_low(theta) <= L <= 2.047 + cot(theta): {len(boxes)} initial boxes, {n} final, "
          f"{len(bad)} failures ({time.time() - t_start:.0f} s)")
    sys.exit(0)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "topup":
    # close the gap between each cell's last box and the Cor. G' boundary sqrt(zeta^2 - 1) + cot(theta) at the cell's
    # smaller theta (coverage check found gaps up to 0.0044)
    from lif.zalgaller import ZETA
    g = math.sqrt(ZETA ** 2 - 1); MAXNODES = 1500; boxes = []
    for t in np.arange(45, 72.5 - 1e-9, 0.25):
        L = L_low(t); top = None
        while L < L_high(t + 0.25) + 1e-9: top = L + 0.1; L += 0.1
        need = g + 1 / math.tan(math.radians(t)) + 1e-6
        if top < need: boxes.append((t, t + 0.25, top - 0.01, need + 0.01))
    bad = []
    with Pool(3) as p:
        for res in p.imap_unordered(region_job, boxes):
            for box, good, info in res:
                if not good: bad.append(box); print("FAILED", box, info, flush=True)
    print(f"top-up: {len(boxes)} boxes, {len(bad)} failures"); sys.exit(1 if bad else 0)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "extend":
    # new cells theta in [40, 45) and [72.5, 80], with the top-up to the Cor. G' line at each cell's smaller theta
    from lif.zalgaller import ZETA
    g = math.sqrt(ZETA ** 2 - 1); MAXNODES = 1500; boxes = []
    cells = list(np.arange(40, 45 - 1e-9, 0.25)) + list(np.arange(72.5, 80 - 1e-9, 0.25))
    for t in cells:
        L = L_low(t); need = g + 1 / math.tan(math.radians(t)) + 1e-6
        while L < need: boxes.append((t, t + 0.25, L, min(L + 0.1, need + 0.01))); L += 0.1
    bad = []; t_start = time.time(); n = 0
    with Pool(3) as p:
        for res in p.imap_unordered(region_job, boxes):
            for box, good, info in res:
                n += 1
                if not good: bad.append(box); print("FAILED", box, info, flush=True)
    print(f"extension theta in [40, 45) and [72.5, 80]: {len(boxes)} initial boxes, {n} final, {len(bad)} failures "
          f"({time.time() - t_start:.0f} s)")
    sys.exit(1 if bad else 0)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "bottom":
    # Round-7 simplification: K(theta, L0) is contained in K(theta, L) for L >= L0, so E(K(theta, L0)) = zeta gives
    # E(K(theta, L)) = zeta for all L >= L0 (E is monotone under inclusion and E <= zeta). One box per 0.25 deg theta-cell
    # at L0 = L_low(theta), with L0 exact (decimal string -> arb).
    MAXNODES = 1500
    boxes = [(t, t + 0.25, L_low(t), L_low(t) + 0.1) for t in np.arange(40, 80 - 1e-9, 0.25)]
    bad = []; t_start = time.time(); n = 0
    with Pool(3) as p:
        for res in p.imap_unordered(region_job, boxes):
            for box, good, info in res:
                n += 1
                if not good: bad.append(box); print("FAILED", box, info, flush=True)
    print(f"bottom boxes (40 <= theta <= 80, L = L_low(theta), exact L0): {len(boxes)} initial boxes, {n} final, "
          f"{len(bad)} failures ({time.time() - t_start:.0f} s)")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    # map: small sample boxes (theta width 0.25 deg, L width 0.1) at theta = 40..80 step 2.5, L = 1.6..3.6 step 0.2
    MAXNODES = 400
    boxes = [(t, t + 0.25, L, L + 0.1) for t in np.arange(40, 80.1, 2.5) for L in np.arange(1.6, 3.61, 0.2)]
    t0 = time.time(); ok = []
    with Pool(3) as p:
        for box, good, info in p.imap_unordered(job, boxes):
            print(f"theta [{box[0]:.1f}, {box[1]:.1f}] L [{box[2]:.1f}, {box[3]:.1f}]: {'CERTIFIED' if good else 'no'} ({info})", flush=True)
            if good: ok.append(box)
    print(f"{len(ok)} of {len(boxes)} boxes certified ({time.time() - t0:.0f} s)")
