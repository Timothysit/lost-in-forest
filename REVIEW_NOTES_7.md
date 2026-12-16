# Independent Review Notes — Round 7

Review keyed to `REVIEW_GUIDE_7.md`, covering **Theorems Q, Q′** (`proof_thin_triangles.md` §17; `scripts/polygons/para_bnb.py`, `para_bnb_cert.py`, `para_region_cert.py`) and **Proposition S″** (`proof_thin_triangles.md` §15.8; `scripts/proof/phase2_ray_cert.py`).

Legend: `✔` checked and sound, `✘` error, `?` unclear / minor fix needed.

---

## Summary Verdict

- **Theorems Q & Q′ (`Q1`–`Q6`):** All `✔`. The parallelogram width-LP + branch-and-bound + arb weak-duality method is mathematically sound, clean, and genuinely elegant. Two small actionable notes on `para_region_cert.py`:
  1. Passing binary floats `L0 = 2.2` and `2.6` into `arb(L0)` shifts the certified lower edge up by $+1.78\times 10^{-16}$ and $+8.88\times 10^{-17}$ above exact decimals `22/10` and `26/10` (trivially fixed with exact rationals or `L0 - 1e-12`, verified on all 7 boundary steps).
  2. By set inclusion $K(\theta, L_0) \subset K(\theta, L) \subset S$ (and because `BoxProblem` never uses `L1`), certifying the **160 bottom boxes** at $L_0 = L_{\text{low}}(\theta)$ already implies $E(K(\theta, L)) = \zeta$ for **all** $L \ge L_{\text{low}}(\theta)$ — making the 500 upper-$L$ boxes, the 7 `topup` boxes, and Corollary G′ valid but unnecessary!
- **Proposition S″ (`S1`–`S3` `✔`, `S4` `?`):** The certificate in `phase2_ray_cert.py` is sound and reproduces identically, with two minor discrepancies between the code and the write-up in §15.8:
  1. **S2 text:** §15.8 lines 1291–1294 claim $F - 1$ has an exact zero at $t_1 + \varepsilon$ (factored out) and no zero at $180^\circ - t_1 - \varepsilon$. In fact, by reflection symmetry **neither** cut endpoint is a zero of $F - 1$ past $g^*$ (both have identical slack $F - 1 \approx q\tan t_1\sin(g - 2t_1 - \varepsilon) > 0$), and **neither** `(Pe, B, B)` nor `(Pme, A, A)` ever fires in the factoring check; `F_low >= 1` certifies both ends directly.
  2. **S4 boundary (`?`):** Exact $g^* = 29.6245675^\circ$, so $g^* + 0.01^\circ = 29.6345675^\circ$, whereas `phase2_ray_cert.log` starts at `29.6346°` — missing a $3.25\times 10^{-5}$ deg sliver. Confirmed `[29.6345, 29.6346]` certifies immediately.
- **Literature note (Novelty, Question 2):** Finch–Wetzel's (2004) fat-forest theorem already gives exact escape lengths $E(K) = \operatorname{diam}(K)$ for all rhombi with $60^\circ \le \theta \le 90^\circ$ and all parallelograms with $30^\circ \le \arctan\frac{1}{L+\cot\theta} \le \theta - 30^\circ$ (including the negative control $K(70^\circ, 1.2)$). However, Theorems Q and Q′ appear genuinely new as the first non-trivial exact $E(K) = \zeta$ results for non-rectangular parallelograms beyond rectangle containment (Corollary G′).

---

## Part 1: Theorems Q and Q′ (Parallelograms)

### Q1. Fit criterion and orientation conventions — `✔`
- Checked against `proof_thin_triangles.md` §17 (lines 1383–1386, 1427–1429, 1455–1458), `scripts/polygons/para_bnb.py` (lines 21–22, 35–48), `para_bnb_cert.py` (lines 42–49), and `para_region_cert.py` (lines 32–42).
- For $K = \operatorname{conv}\{(0,0), (L,0), (L+\cot\theta, 1), (\cot\theta, 1)\}$ with $0 < \theta < 90^\circ$:
  - Horizontal strip $S = \{p : 0 \le p\cdot u(90^\circ) \le 1\}$ has normal $n_1 = u(90^\circ) = (0,1)$ and width $1$.
  - Slanted strip $S_2 = \{p : -h_2 \le p\cdot u(90^\circ + \theta) \le 0\}$ has normal $n_2 = u(90^\circ + \theta) = (-\sin\theta, \cos\theta)$ and width $h_2 = L\sin\theta$ (checked on all 4 vertices: $p\cdot n_2 \in \{0, -L\sin\theta\}$).
  - Thus $K = S \cap S_2$.
- For any compact $C = \operatorname{conv}\Gamma$, $C + v \subset \operatorname{int} K = \operatorname{int} S \cap \operatorname{int} S_2$ iff $v\cdot n_1 \in (-\min_{C} x\cdot n_1,\; 1 - \max_{C} x\cdot n_1)$ and $v\cdot n_2 \in (-h_2 - \min_{C} x\cdot n_2,\; -\max_{C} x\cdot n_2)$. Because $\theta \in (0^\circ, 180^\circ)$, $n_1$ and $n_2$ are linearly independent, so $v \mapsto (v\cdot n_1, v\cdot n_2)$ is surjective onto $\mathbb{R}^2$; hence a valid translation $v$ exists iff both intervals are nonempty, i.e. $w_C(n_1) < 1$ and $w_C(n_2) < h_2$.
- Orientation convention: rotating $C$ by $R_{-\rho}$ (equivalently rotating $K$ by $R_{+\rho}$) gives widths $w_C(90^\circ + \rho)$ across $S$ and $w_C(90^\circ + \rho + \theta)$ across $S_2$. This matches `wk(r) = (k90 + r) % M` and `kk = (k + kth) % M` in all three scripts (with $w_C$ $\pi$-periodic, working modulo $M = N/2$ is exact). *(Note: `REVIEW_GUIDE_7.md` line 44 writes $w(n - \rho)$ while §17 uses the reparameterization $\rho \mapsto -\rho$, giving $w(90^\circ + \rho)$ and $w(90^\circ + \theta + \rho)$; both are completely equivalent over $\rho \in \mathbb{R}/\pi\mathbb{Z}$.)*

### Q2. The length bound — `✔`
- Checked against `proof_thin_triangles.md` §17 (lines 1459–1465) and `scripts/polygons/para_bnb_cert.py` (lines 31–33, 40–41, 93).
- **$\ell \ge \operatorname{per}(C) - \operatorname{diam}(C)$:** Closing $\Gamma$ with the straight segment between its endpoints produces a closed curve of length $\le \ell + \operatorname{diam}(C)$ with convex hull $C$, whose length is $\ge \operatorname{per}(C)$ (including the degenerate case where $C$ is a line segment, where $\operatorname{per}(C) = 2\operatorname{diam}(C)$ and equality holds).
- **$\operatorname{per}(C) \ge \cos(\Delta/2)\operatorname{per}(P)$:** Let $q_j \in C \cap L_j$ be a support point of $C$ in direction $u_j = u(j\Delta)$, and $V_j = L_j \cap L_{j+1}$ the polygon vertex. Since $q_j \in [V_{j-1}, V_j]$ and $q_{j+1} \in [V_j, V_{j+1}]$, we have $q_{j+1} - q_j = \alpha_j t_j + \beta_j t_{j+1}$ with $\alpha_j = |q_j V_j| \ge 0$, $\beta_j = |V_j q_{j+1}| \ge 0$, and $t_j = u(j\Delta + 90^\circ)$. Dotting with the unit bisector $b_j = (t_j + t_{j+1}) / (2\cos(\Delta/2))$ gives
  $$|q_{j+1} - q_j| \ge (q_{j+1} - q_j)\cdot b_j = \cos(\Delta/2)(|q_j V_j| + |V_j q_{j+1}|),$$
  valid even if edges degenerate to length $0$ or $C$ is a segment. Since $q_0, \dots, q_{N-1}$ lie in cyclic CCW order on $\partial C$, summing over $j$ gives $\operatorname{per}(C) \ge \sum_j |q_{j+1} - q_j| \ge \cos(\Delta/2)\operatorname{per}(P)$.
- **$\operatorname{edge}_j(h) \ge 0$ and $\operatorname{per}(P) = 2\tan(\Delta/2)\sum_j h_j$:** Solving $V_j = L_j \cap L_{j+1}$ and $V_{j-1} = L_j \cap L_{j-1}$ in the $(u_j, t_j)$ frame gives $\operatorname{edge}_j(h) = (h_{j-1} + h_{j+1} - 2\cos\Delta\,h_j)/\sin\Delta \ge 0$ (since $q_j \in [V_{j-1}, V_j]$), matching line 41 (`-edge_j <= 0`). Summing over $j$ gives $\frac{2(1-\cos\Delta)}{\sin\Delta}\sum h_j = 2\tan(\Delta/2)\sum h_j$, matching lines 33 and 93.
- **$\operatorname{diam}(C) \le \max_k W_k / \cos(\Delta/2)$:** For any direction $k\Delta + x$ ($x \in [0, \Delta]$), $u(k\Delta + x) = a(x) u_k + b(x) u_{k+1}$ with $a(x) = \sin(\Delta - x)/\sin\Delta \ge 0$, $b(x) = \sin x/\sin\Delta \ge 0$, and $a(x) + b(x) = \cos(\Delta/2 - x)/\cos(\Delta/2) \le 1/\cos(\Delta/2)$. By sublinearity of $w_C$, $w_C(k\Delta + x) \le a(x) W_k + b(x) W_{k+1} \le \max(W_k, W_{k+1})/\cos(\Delta/2)$. Taking $\min_{0 \le d < M}$ over the LP lower bounds of $\cos(\Delta/2)\operatorname{per}(P) - W_d/\cos(\Delta/2)$ (lines 92–97) is therefore a rigorous lower bound on $\ell$.

### Q3. Normalisation and branch and bound — `✔`
- Checked against `proof_thin_triangles.md` §17 (lines 1455–1458, 1466–1471) and `scripts/polygons/para_bnb_cert.py` (lines 101–115).
- For any escape path $\Gamma$ of $K$ with $\ell < \zeta$, Zalgaller's theorem implies $U = \{\rho \in \mathbb{R}/\pi\mathbb{Z} : w_C(90^\circ + \rho) < 1\}$ is nonempty (and open by continuity of $w_C$). Rotating $\Gamma$ shifts $U$ so that $0 \in U$.
- Every such $\Gamma$ induces a definite truth assignment on $\{0, \dots, M-1\}$ with `0: True` ($r \in U \implies W_{\text{wk}(r)} \le 1$ and $W_{(\text{wk}(r) + k_\theta) \bmod M} \ge h_2$; $r \notin U \implies W_{\text{wk}(r)} \ge 1$).
- Undecided indices impose no LP constraint (valid relaxation). `bnb_cert` starts at `{0: True}`, branches every remaining $r \in \{1, \dots, M-1\}$ into `False` and `True`, and records any unpruned leaf or `maxnodes` cutoff in `leaves` (lines 110–111). Thus `len(leaves) == 0` guarantees every assignment extending `{0: True}` is covered by a pruned node.

### Q4. Certificate (`para_bnb_cert.py`, `cert_lp`) — `✔`
- Checked `scripts/polygons/para_bnb_cert.py` lines 18–98 line by line.
- **Weak duality signs (lines 65–82):** For $\lambda \le 0$ (`np.minimum(..., 0)`), $\mu$ free, $n_l \ge 0$ (`np.maximum(..., 0)`), $n_u \le 0$ (`np.minimum(..., 0)`), any feasible $x$ satisfying $Ax \le b$, $A_{\text{eq}} x = 0$, $\text{lo} \le x \le \text{up}$, $|x_j| \le B_{\max}$ satisfies
  $$c^T x = (A^T \lambda + A_{\text{eq}}^T \mu + n_l + n_u)^T x + r^T x \ge \lambda^T b + n_l^T \text{lo} + n_u^T \text{up} - B_{\max}\|r\|_1.$$
  Verified every line: `Aeq` sets $h_0 = h_{N/4} = 0$ ($N = 72$ is divisible by 4, so $N/4 = 18$ corresponds to $90^\circ$); `extra_col` correctly adds coefficient $-1$ on column $N$ ($s$) in every inequality row (`r[N] -= li * arb(-1)`, line 73); `Bmax` is `5.0` (main LP) or `100.0` (aux LP, where $0 \le s \le 100$).
- **Box bound $|h_j| \le 5$:** Translating $C$ so $h_0 = h_{N/4} = 0$ puts $C \subset [-\operatorname{diam}(C), 0]^2$, so every $x \in C$ has $\|x\| \le \sqrt{2}\operatorname{diam}(C) < \sqrt{2}\zeta \approx 3.222 < 5$, hence $|h_j| < 5$.
- **Infeasibility test (lines 88–90):** Any feasible $h$ in the box yields a feasible point $(h, s = 0)$ of the auxiliary LP with objective $0$; hence a certified dual lower bound `sv.lower() > 0` proves infeasibility.
- **Ball arithmetic & rounding:** Verified in `python-flint` that `abs(arb)` upper-bounds $\max|r_j|$ so `(val - Bmax * resid).lower()` is rigorous; `ZETA_A` matches `lif.zalgaller.ZETA` to 29 digits (`2.2782916414404375436614925707 +/- 4.10e-29`); and `ZETA_UP = float(ZETA_A.upper()) + 1e-15` strictly exceeds the combined $\le 4.44\times 10^{-16}$ float-rounding error of `float(v.lower())` and `float(ZETA_A.upper())`.
- For Theorem Q's parameters, `float(2.0)` is exact and `float(2.8) = 28/10 - 1.78e-16` is slightly *below* exact `2.8` (conservative for $-W \le -h_2$).

### Q5. Boxes of Theorem Q′ (`para_region_cert.py`, `BoxProblem`) — `✔` (with minor precision nit and simplification)
- Checked `scripts/polygons/para_region_cert.py` lines 17–135 and `proof_thin_triangles.md` lines 1476–1490.
- **Relaxed $S_2$ constraint (`BoxProblem`, lines 18–40):** For $\theta = m\Delta + x \in [t_0, t_1] \subset [m\Delta, (m+1)\Delta]$ ($0 \le x_0 \le x \le x_1 \le \Delta = 5^\circ$), sublinearity gives $w_C(k_1\Delta + x) \le a(x) W_{k_1} + b(x) W_{k_2}$. On $[0, 5^\circ]$, $a(x) = \sin(\Delta - x)/\sin\Delta$ is decreasing and $b(x) = \sin x/\sin\Delta$ is increasing; since $W_{k_1}, W_{k_2} \ge 0$ for every true hull $C$ and $\sin\theta$ is increasing on $[40^\circ, 80^\circ]$, every $(K(\theta, L))$ in the box satisfies
  $$a(x_0) W_{k_1} + b(x_1) W_{k_2} \ge L_0 \sin t_0.$$
  All $\theta$ endpoints are exact dyadic multiples of $0.25^\circ$, so `t0, t1, m*D` are exact in binary64 and every box lies strictly inside one $5^\circ$ cell.
- **Coverage:** Verified that `region` (`[45°, 72.5°]`, 510 boxes), `topup` (7 boxes, closing gaps up to `0.00439` to $\sqrt{\zeta^2 - 1} + \cot t_0 + 10^{-6}$), and `extend` (`[40°, 45°) ∪ [72.5°, 80°]`, 143 boxes) tile all 160 contiguous $0.25^\circ$ $\theta$-cells across $[40^\circ, 80^\circ]$ with `L_low` matching Theorem Q′'s statement at every jump point (`42.5, 47.5, 55, 67.5, 72.5`).
- **Two actionable findings:**
  1. *Float rounding on `L_low = 2.2` and `2.6` (lines 25, 62):* in binary64, `float(2.2) - 22/10 = +1.78e-16` and `float(2.6) - 26/10 = +8.88e-17` round *up*, so `arb(L0)` certifies $L \ge 2.2 + 1.78\times 10^{-16}$ and $L \ge 2.6 + 8.88\times 10^{-17}$ rather than exact decimals `2.2`, `2.6`. Spot-checked all 7 step boundaries (`40.0, 42.5, 47.5, 55.0, 67.5, 72.5, 79.75`) with `L0 = L_low - 1e-12`: all 7 pass cleanly (`worst 2.2785`–`2.3762`), so constructing `L0` as an exact rational `arb` (e.g. `arb(22)/10`) fixes this cleanly.
  2. *Major simplification (redundancy of the $L$-loop and Corollary G′):* Notice `BoxProblem` never uses `L1`, and geometrically $K(\theta, L_0) \subset K(\theta, L) \subset S$ for all $L \ge L_0$, so $\zeta = E(K(\theta, L_0)) \le E(K(\theta, L)) \le E(S) = \zeta$! Certifying just the **160 bottom boxes** at $L_0 = L_{\text{low}}(\theta)$ already certifies **all** $L \ge L_{\text{low}}(\theta)$ without needing the 500 upper-$L$ boxes, the 7 `topup` boxes, or Corollary G′. (The current run is completely valid, just ~4× more work than needed.)
  3. *Defensive exit code (lines 98, 116, 135):* `region`, `topup`, and `extend` all end with `sys.exit(0)` even if `len(bad) > 0`; changing to `sys.exit(1 if bad else 0)` is safer (confirmed `results/logs/para_region_cert.log` has 0 failures).

### Q6. Zalgaller's theorem and minimum width 1 — `✔`
- Classical Zalgaller theorem gives $E(S) = \zeta$, so any escape path of $K \subset S$ with length $< \zeta$ cannot escape $S$.
- Since the minimum width of a convex polygon is attained perpendicular to an edge, $\operatorname{width}(K(\theta, L)) = \min(1, h_2)$. Verified $h_2 > 1$ everywhere: Theorem Q has $h_2 = 2.145$ and $1.732$; Theorem Q′ has $\min_{[40^\circ, 80^\circ]} L_{\text{low}}(\theta)\sin\theta = 2.6\sin 42.5^\circ \approx 1.7565 > 1$ (and `para_region_cert.py` line 55 also guards `L0 * sin(t0) < 1`).
- Verified Theorem Q's non-containment remark (`proof_thin_triangles.md` lines 1451–1452): $L - \cot\theta = 1.961, 1.423 < \sqrt{\zeta^2 - 1} = 2.0471$ (no $1 \times 2.047$ rectangle fits), and $\operatorname{diam} K = 3.774, 2.765 < 2\cot\psi \approx 3.833$ (no Theorem A triangle of width 1 even has a base short enough to fit).

---

## Part 2: Proposition S″ (Isosceles Ray Past $g^*$)

### S1. Cut curve and length — `✔`
- Checked against `proof_thin_triangles.md` §15.8 (lines 1285–1288) and `scripts/proof/phase2_ray_cert.py` (lines 30–55, 73–75).
- For $T(g, g)$ with $g \ge g^* + 0.01^\circ$, $s = 2g > 2\psi$ so §15.1's length formula holds once `r1 > 0` and `r2 > 0` (checked per box on lines 73–74) and `t1 + eps < PI/2 - s` (checked on line 75).
- Replacing both arc ends $(t_1, t_1+\varepsilon)$ and $(180^\circ - t_1 - \varepsilon, 180^\circ - t_1)$ by their chords reduces the length by exactly $2(\varepsilon - 2\sin(\varepsilon/2)) > 0$.
- Every point in `G["pts"]` (`A, C1, C2, T1, Pe, T2, T1m, Pme, T2m`, plus $B = (0,0)$ via `best = arb(0)`) and every point sampled on the shortened arcs `G["arcs"]` lies on $\Gamma_\varepsilon$, so `h_low` and `F_low` are valid lower bounds.

### S2. Escape certificate and end identities (`phase2_ray_cert.py`, `intervals`) — `✔` (certificate sound; proof text needs a small correction)
- Checked `proof_thin_triangles.md` §15.8 (lines 1289–1294) and `scripts/proof/phase2_ray_cert.py` (lines 62–90).
- On both shortened arc windows $[t_1 + \varepsilon, 90^\circ - s]$ and $[90^\circ + s, 180^\circ - t_1 - \varepsilon]$, the triples $(u(\theta), B, B)$ and $(A + u(\theta), A, A)$ give $F(\theta) \ge 1$ identically (by balance for the $A$-arc). Together with the three checked intervals $[-90^\circ, t_1+\varepsilon]$, $[90^\circ-s, 90^\circ+s]$, $[180^\circ-t_1-\varepsilon, 270^\circ]$, this covers the full $360^\circ$ circle.
- Both endpoint triples `(Pe, B, B)` at $x_R = t_1 + \varepsilon$ and `(Pme, A, A)` at $x_L = 180^\circ - t_1 - \varepsilon$ satisfy $Q\cdot u(x_{\text{end}}) = 1$ identically (passing line 79's `.contains(0)` check).
- **Wording discrepancy in §15.8 lines 1291–1294 (and `REVIEW_GUIDE_7.md` lines 78–80):** §15.8 states that $F - 1$ has an exact zero at $t_1 + \varepsilon$ (factored out) while at $180^\circ - t_1 - \varepsilon$ there is no zero past $g^*$. In fact, by exact reflection symmetry of $T(g, g)$ and $\Gamma_\varepsilon$, **neither** $t_1 + \varepsilon$ **nor** $180^\circ - t_1 - \varepsilon$ is a zero of $F - 1$ past $g^*$: at $t_1 + \varepsilon$, slot 3 is $180^\circ - t_1 - (g - 2t_1 - \varepsilon) < 180^\circ - t_1$, giving identical positive slack $F(t_1 + \varepsilon) - 1 = F(180^\circ - t_1 - \varepsilon) - 1 \approx p\tan t_1\sin(g - 2t_1 - \varepsilon) > 0$ (verified at $g = 30^\circ, \varepsilon = 0.52249^\circ$: both equal `0.001383387...`). Furthermore, because $Q\cdot u(x) = \cos(x - x_{\text{end}}) \le 1$ for both `(Pe, B, B)` and `(Pme, A, A)`, the factoring checks (lines 85–86) **never fire** for either triple (`QR.u(m+90) = +0.00916 > 0` near $t_1+\varepsilon$; `QL.u(m+90) = -0.00916 < 0` near $180^\circ-t_1-\varepsilon$); line 87 (`F_low >= 1`) certifies both cut endpoints directly via their positive slack. The certificate is 100% sound; §15.8 should just be edited to match this symmetry.

### S3. Choice of $\varepsilon$ — `✔`
- Checked `scripts/proof/phase2_ray_cert.py` lines 75, 93–96, 103–104.
- `eps_for(g0)` rounds $\frac{1}{2}(g_0 - 2t_1(2g_0))$ down to a multiple of $2^{-20}$, which is an exact dyadic float and therefore exact as `arb(eps_d)`.
- `e > 0` is enforced on line 104 (certified minimum `0.01394° > 0`), and `t1 + eps < PI/2 - s` on line 75 guarantees both shortened arcs are non-empty.

### S4. Scope — `?` (tiny $3.25\times 10^{-5}$ deg gap at the lower endpoint)
- `proof_thin_triangles.md` lines 1279 and 1301–1303 cleanly exclude $(g^*, g^* + 0.01^\circ)$ and claim $g^* + 0.01^\circ \le g \le 30.8^\circ$.
- However, exact $g^* = 29.62456746\ldots^\circ$, so $g^* + 0.01^\circ = 29.63456746\ldots^\circ$, whereas `phase2_ray_cert.log` starts at `29.6346°` (using the rounded `29.6246 + 0.01`), leaving an uncertified sliver $[29.6345675^\circ, 29.6346^\circ)$ of width $3.25\times 10^{-5}$ deg.
- Verified `phase2_ray_cert.job((29.6345, 29.6346))` passes immediately (`eps = 0.01380°`, `< 0.1 s`); starting the first run at `29.6345` (or stating the lower end as `29.6346°`) closes this cleanly.

---

## Independent Verification Runs & Negative Controls

1. **Proposition S″ (`phase2_ray_cert.py`):**
   - Full rerun on `[29.6346, 29.6746]` (`0.005` step): `30 boxes, 0 failures, smallest eps 0.01394 deg, 0 s` — exact match to log.
   - Full rerun on `[29.6746, 30.8]` (`0.05` step): `52 boxes, 0 failures, smallest eps 0.06951 deg, 0 s` — exact match to log.
   - Extra check on `[29.6345, 29.6346]`: passes (`1 box, eps 0.01380 deg, 0 s`).
   - Negative controls: $1.5(g - 2t_1)$ cut at $g = 29.7^\circ, 30.0^\circ, 30.5^\circ$ and $\varepsilon = 0.2^\circ$ cut at $g = 29.0^\circ, 29.4^\circ$ all fail as expected.
2. **Theorem Q (`para_bnb_cert.py`):**
   - `K(50, 2.8, 5)`: `11 nodes, 0 unpruned leaves, smallest pruned bound 2.360054, 1 s` — exact match to log.
   - `K(60, 2.0, 5)`: `395 nodes, 0 unpruned leaves, smallest pruned bound 2.278739, 23 s` — exact match to log.
   - Negative control `K(70, 1.2, 5)` (`maxnodes=1000`): unpruned full-depth leaves found down to `1.7447 < 1.8563 < ζ` (not certified, as required). *(Note: running `para_bnb_cert.py 70 1.2 5` from CLI uses default `maxnodes=100000`, which runs very long; `para_bnb_cert.log` line 5's `413 nodes, 21 leaves` clearly used a smaller `maxnodes` cap.)*
   - Negative control `K(40, 2.4, 5)` (`para_bnb.py`, `maxnodes=300`): unpruned leaves found immediately (`2.2505 < ζ`, not closed). *(Minor bug noticed in exploratory `para_bnb.py` line 68: `if verbose: print(...); continue` places `continue` inside `if verbose:`, causing `IndexError` when called with `verbose=False`; does not affect certified `para_bnb_cert.py`.)*
3. **Theorem Q′ (`para_region_cert.py`):**
   - Did not re-run the full 13-minute 660-box batch; audited code, coverage, and `results/logs/para_region_cert.log` (`510 + 7 + 143` boxes, `0 failures`), and independently certified 7 boundary boxes across all 6 steps (`40.0, 42.5, 47.5, 55.0, 67.5, 72.5, 79.75`) with conservative `L0 = L_low - 1e-12` — all 7 passed cleanly (`49`–`325` nodes, worst pruned bounds `2.2785`–`2.3762`).

---

## Answers to Questions Outside the Proofs

1. **The conjecture $E(K) = \min(\zeta w, \operatorname{diam} K)$ (`proof_thin_triangles.md` §17, lines 1420–1421, 1493–1494):**
   - Clearly labelled as a conjecture, and the warning about Deng's thin rhombi is right next to it on line 1421.
   - Two small phrasing improvements:
     - The parenthetical *"parallelograms with no bent shortcut"* is slightly circular (since any curve beating $\min(\zeta w, \operatorname{diam} K)$ is a bent shortcut). Better to phrase it as *"for parallelograms away from the thin-rhombus regime"* (and note that the boundary between the bent-optimum regime and the $\min(\zeta w, \operatorname{diam} K)$ regime is open).
     - Briefly echo the Deng thin-rhombus caveat at line 1494 as well, so a reader jumping straight to Theorem Q′ sees the limitation immediately.

2. **Novelty (prior exact escape lengths for parallelograms):**
   - **Important prior result to credit:** **Finch & Wetzel (2004)** (*"Lost in a Forest"*, *Amer. Math. Monthly*, building on Wetzel/Besicovitch) proved the **fat-forest theorem**: any convex region $K$ containing a $60^\circ$ rhombus whose long diagonal equals $\operatorname{diam}(K)$ has exact escape length $E(K) = \operatorname{diam}(K)$ (attained by a straight segment).
   - For parallelograms $K(\theta, L)$, this holds whenever $\theta \ge 60^\circ$ and $30^\circ \le \arctan\frac{1}{L + \cot\theta} \le \theta - 30^\circ$ — which covers **all rhombi with $60^\circ \le \theta \le 90^\circ$** as well as a 2-D family of fat parallelograms, **including the negative control $K(70^\circ, 1.2)$** ($\arctan\frac{1}{1.2 + \cot 70^\circ} = 32.59^\circ \in [30^\circ, 40^\circ]$)!
   - On the other hand, we are not aware of any prior non-trivial exact $E(K) = \zeta w$ results for non-rectangular parallelograms beyond rectangle containment (Jones–Schaer / Corollary G′) or the trivial $h_2 \ge \zeta$ bound. So crediting Finch–Wetzel for the fat/diagonal regime while claiming Theorems Q and Q′ as new for the non-trivial $E = \zeta$ regime is accurate and fair.

3. **Scope of the negative results in §16–§17 (`proof_thin_triangles.md` lines 1352–1411):**
   - **§17 (disjunctive-calibration obstruction, lines 1381–1411):** Properly scoped throughout to the Zalgaller-measure disjunctive calibration.
   - **§16 Step 2b (kinked caliper, lines 1352–1367):** Line 1363 is properly scoped (*"no calibration of this type certifies a kinked curve with tight unit arcs"*), but line 1365–1366 overreaches slightly (*"**Conclusion:** the true optimum past the arc boundary is not a kinked caliper; its arcs must leave the unit circle near the kink"*). Step 2b only ruled out one density-1 + single-atom calibration ansatz analytically and observed slack numerically; soften to *"this strongly indicates..."* / *"no calibration of this ansatz..."*.
   - **§16 Step 3 (shoulder ansatz, lines 1369–1379):** Line 1377–1378 (*"neither a single kink nor a constant-radius shoulder can be calibrated"*) should specify *"by a density-1 Zalgaller-type measure"* to match the accurate scoping in the very next sentence (lines 1378–1379).

---

## Minor Polish List

1. **`proof_thin_triangles.md` §15.8 lines 1291–1294:** Correct the description of $t_1 + \varepsilon$ vs $180^\circ - t_1 - \varepsilon$ (neither is a zero of $F - 1$ past $g^*$; both have identical positive slack $p\tan t_1\sin(g - 2t_1 - \varepsilon)$ certified directly by `F_low`).
2. **`proof_thin_triangles.md` §15.8 line 1279 / `phase2_ray_cert.log`:** Either re-run the first range from `29.6345` to cover exact $g^* + 0.01^\circ = 29.6345675^\circ$, or state the lower endpoint as `29.6346°`.
3. **`scripts/polygons/para_region_cert.py`:** Use exact rational `arb` (or `L0 - 1e-12`) for `L_low` to eliminate the $+1.8\times 10^{-16}$ binary64 rounding on `2.2` and `2.6`; exit nonzero if `bad` is nonempty (lines 98, 116, 135); optionally simplify to the 160 bottom boxes via $K(\theta, L_0) \subset K(\theta, L) \subset S$.
4. **`proof_thin_triangles.md` §16 lines 1365–1366, 1377–1378:** Scope the two negative conclusions explicitly to the density-1 calibration ansatz.
5. **`proof_thin_triangles.md` §17:** Credit Finch–Wetzel (2004) for fat parallelograms ($E = \operatorname{diam} K$, including $60^\circ$–$90^\circ$ rhombi and $K(70^\circ, 1.2)$) and tighten the conjecture wording on line 1420.
6. **`scripts/polygons/para_bnb.py` line 68:** Move `continue` onto its own line so `verbose=False` does not raise `IndexError` on unpruned leaves.
