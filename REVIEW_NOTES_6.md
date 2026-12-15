# Independent Review Notes — Round 6

Review keyed to `REVIEW_GUIDE_6.md`, covering **Proposition S′** (`proof_thin_triangles.md` §15.6–15.7; `scripts/proof/phase2_sharp_cert.py`) and **Theorem T″** (`proof_thin_triangles.md` §13; `scripts/polygons/asym_cert.py`).

Legend: `✔` checked and sound, `✘` error, `?` unclear / needs revision.

---

## Summary Verdict

- **Proposition S′ (`S1`–`S6`):** All `✔`. The proof and 214-box ball-arithmetic certificate rigorously prove $E(T(\alpha,\beta)) < L(s)w$ on the stated band $2\psi \le s \le 2g^*$, $2t_1(s) < \max(\alpha,\beta) \le 2t_1(s) + 1^\circ$.
- **Theorem T″ (`T1`–`T6`):** All `✔`. The 3-D box certificate logic, rational NC relaxations, arb-ball convex checks, elementary inequalities, and region coverage are mathematically sound. The `2.2800` worst NC bound is identified as relaxation slack on a level-1 (`0.05 × 0.05 × 0.025`) box `[3.20, 3.25] × [0.30, 0.35] × [0, 0.025]` (splitting once raises it to `≥ 2.3153`).
- **One substantive exposition issue outside the proofs (see Question 1 below):** §15.6 line 1222 (and `REVIEW_GUIDE_6.md` line 110) calls Proposition S′ *"the rigorous version"* of the isosceles-line claim for $g > g^*$ (Gibbs's $29.62^\circ$–$30.8^\circ$ range). Because Proposition S′ assumes $s \le 2g^*$, **no isosceles triangle with $g > g^*$ lies in Proposition S′** (they have $s = 2g > 2g^*$ and violate both the certificate's $s \le 59.2493^\circ$ cap and Case 2's $\alpha < 2t_1$ hypothesis). The $g > g^*$ isosceles statement is therefore still `[N]` only, unless S′ is extended past $s = 2g^*$.

---

## Part 1: Proposition S′ (Sharpness of $\max(\alpha,\beta) = 2t_1(s)$)

### S1. Domain of $\Gamma$ on the band — `✔`
- Checked against `proof_thin_triangles.md` §15.1–15.2 and §15.7 (lines 1226–1233), and `scripts/proof/phase2_escape_cert.py` (`geometry`, `check_box`).
- On $2\psi \le s \le 2g^*$ ($55.110^\circ \le s \le 59.249^\circ$) and $4t_1(s) - s < |d| \le 4t_1(s) - s + 2^\circ$:
  - $4t_1(s) - s$ is strictly decreasing in $s$, from $11.363^\circ$ at $s = 2\psi$ to $0^\circ$ at $s = 2g^*$, so $|d| \le 13.363^\circ \ll s$.
  - Hence $\min(\alpha,\beta) = (s - |d|)/2 \ge 20.87^\circ > 0$ and $\max(\alpha,\beta) = (s + |d|)/2 \le 34.24^\circ$, so $2\alpha, 2\beta \in (41.7^\circ, 68.5^\circ) \subset (0^\circ, 180^\circ)$ (well clear of $0^\circ$ and $180^\circ$).
  - The $B$-arc span $90^\circ - s - t_1(s) \ge 90^\circ - 59.249^\circ - 14.812^\circ = 15.94^\circ > 0$, so $t_1 < 90^\circ - s$ strictly throughout.
  - Because the 6 exact end identities and 2 arc-window identities depend only on the geometric definitions of $\Gamma$ (valid whenever $\alpha, \beta > 0$, $t_1 < 90^\circ - s$, and $r_1, r_2 > 0$), $r_1, r_2 > 0$ is checked per box inside `check_box`, and $c \ge 0$ depends only on $s \ge 2\psi$, `phase2_escape_cert.check_box` applies without modification on the band.

### S2. Case 1 ($t \in I = (t_1, t_1+\varepsilon)$) — `✔`
- Checked against `proof_thin_triangles.md` §15.7 (lines 1240–1245).
- On $I = (t_1, t_1+\varepsilon)$, $t$ lies in the $B$-arc normal range $[t_1, 90^\circ-s]$, so $h(t) = 1$.
- $t + \pi \in (180^\circ + t_1, 180^\circ + t_1 + \varepsilon) \subset [180^\circ - t_1, 270^\circ]$ ($B$'s normal cone), so $h(t+\pi) = B\cdot u(t+\pi) = 0$.
- Since $B = (0,0) \in \Gamma$, $h \ge 0$ in all directions, so $F(t) - 1 = p h(t+\pi+\alpha) + q h(t+\pi-\beta) \ge q h(t+\pi-\beta)$.
- Writing $t + \pi - \beta = 180^\circ - t_1 - \delta$ gives $\delta = \beta - t_1 - t \in (\beta - 2t_1 - \varepsilon, \beta - 2t_1) \subset (0^\circ, 1^\circ) \subset (0^\circ, 90^\circ)$ for $0 < \varepsilon < \beta - 2t_1$.
- Direct check of the end-segment vertex: $T_1' = A + u(180^\circ - t_1) = (\sec t_1 - \cos t_1, \sin t_1) = \tan t_1(\sin t_1, \cos t_1)$, so segment $T_1' B$ has length $\tan t_1$ and outward normal $180^\circ - t_1$.
- Applying `gain_lemma` with $\varphi = t_1$ gives $T_1' \cdot u(180^\circ - t_1 - \delta) = \tan t_1 \sin\delta$, hence $F(t) - 1 \ge q \tan t_1 \sin(\beta - 2t_1 - \varepsilon) > 0$.

### S3. Case 2 ($t + \pi + \alpha \in I$) — `✔`
- Checked against `proof_thin_triangles.md` §15.7 (lines 1232, 1247–1248).
- Since $s \le 2g^*$ implies $s \le 4t_1(s)$ and $\beta > 2t_1(s)$, we have $\alpha = s - \beta < 2t_1(s)$, so $t_1 - \alpha > -t_1$.
- With $0 < \varepsilon < \alpha$, $\theta \equiv t + \pi \in (t_1 - \alpha, t_1 - \alpha + \varepsilon) \subset (-t_1, t_1)$.
- By (W), $F(t) \ge \operatorname{width}(\theta) \ge (A - B)\cdot u_\theta = \sec t_1 \cos\theta$.
- Fixing any $\varepsilon_0 \in (0, \min(\alpha, \beta - 2t_1))$, the closed interval $[t_1 - \alpha, t_1 - \alpha + \varepsilon_0]$ lies strictly inside $(-t_1, t_1)$, so $\min_{\theta \in [t_1-\alpha, t_1-\alpha+\varepsilon_0]} (\sec t_1 \cos\theta - 1) > 0$ is strictly positive and independent of $\varepsilon \le \varepsilon_0$.

### S4. Case 3 ($t + \pi - \beta \in I$) — `✔`
- Checked against `proof_thin_triangles.md` §15.7 (lines 1250–1251) and `scripts/proof/phase2_sharp_cert.py` (`check_c3`, lines 29–39).
- Since $\varepsilon < \beta - 2t_1 \le 1^\circ$, $\theta \equiv t + \pi \in (t_1 + \beta, t_1 + \beta + \varepsilon) \subset [t_1 + \beta, t_1 + \beta + 1^\circ]$, which is enclosed by `th = G["t1"] + b + ball(0, 1) * DEG` (line 34).
- Line 35 verifies `th > PI / 2 - s`, and line 36 verifies `G["t1"] + b + 2 * ONE <= PI / 2 + d` (a $1^\circ$ buffer inside $C_1$'s cone $[90^\circ - s, 90^\circ + d]$). Also $\theta + \pi \in (215^\circ, 240^\circ) \subset [180^\circ - t_1, 270^\circ]$ ($B$'s cone), so $\operatorname{width}(\theta) = C_1 \cdot u_\theta$ is exact. *(Even without the cone checks, $C_1, B \in \Gamma$ and (W) unconditionally give $F(t) \ge (C_1 - B)\cdot u_\theta = C_1 \cdot u_\theta$.)*
- Line 37–39 certifies $C_1 \cdot u_\theta - 1 \ge 0.0407 > 0$ uniformly over all 107 boxes with $\beta > \alpha$.

### S5. Chord cut and $\varepsilon$-dependence — `✔`
- Checked against `proof_thin_triangles.md` §15.7 (lines 1234–1238, 1253–1254).
- With $0 < \varepsilon < \min(\alpha, \beta - 2t_1) \le 1^\circ < 15.94^\circ \le 90^\circ - s - t_1$, the cut piece lies strictly inside the $B$-arc.
- Replacing a unit-circle arc of angle $\varepsilon$ by its chord reduces length by $\varepsilon - 2\sin(\varepsilon/2) > 0$, leaves $h$ unchanged outside $I = (t_1, t_1+\varepsilon)$, and decreases $h$ on $I$ by at most $1 - \cos(\varepsilon/2) = O(\varepsilon^2)$.
- Fixing $\varepsilon_0 \in (0, \min(\alpha, \beta - 2t_1))$ yields positive $\varepsilon$-independent lower bounds on $F(t) - 1$ for all $0 < \varepsilon \le \varepsilon_0$ in all three cases (Case 1: $q\tan t_1\sin(\beta - 2t_1 - \varepsilon_0)$; Case 2: $\min_{[t_1-\alpha, t_1-\alpha+\varepsilon_0]}\sec t_1\cos\theta - 1$; Case 3: $0.0407$), while the total support loss in $F$ is at most $(1 + p + q)(1 - \cos(\varepsilon/2)) = O(\varepsilon^2)$. Choosing $\varepsilon \le \varepsilon_0$ small enough ensures $F_\varepsilon \ge 1$ everywhere while $\operatorname{len}\Gamma_\varepsilon < L(s)$.

### S6. Band coverage and symmetry (`phase2_sharp_cert.py`) — `✔`
- Checked `scripts/proof/phase2_sharp_cert.py` lines 20–26, 42–79.
- Grid bounds: `S0 = 2 * float(PSI.mid()) * 180 / math.pi - 1e-6` $< 2\psi$, `S1 = 59.2493` $> 2g^* \approx 59.249135^\circ$; $d \in [-16, 16]$ easily covers $|d| \le 13.363^\circ$.
- `in_band` (lines 20–26) uses the monotone bounds $t_1(s_1) \le t_1(s) \le t_1(s_0)$ and checks `dmax >= lo - pad and dmin <= hi + pad`, which is conservative (cannot drop a box intersecting the band).
- Because $d$ starts at `-16.0` with step `0.5`, `0.0` is an exact grid boundary and stays exact under bisection, so no box straddles $d = 0$.
- For $s \le 2g^*$ and $\beta > 2t_1(s)$, we have $d = \alpha - \beta = s - 2\beta < 4t_1 - 4t_1 = 0$ strictly, so every point with $\beta > 2t_1$ falls in a box with `bx[3] <= 0` where `check_c3` is executed (107 boxes).
- Mirror symmetry: reflecting $T(\alpha,\beta)$ across a vertical line gives $T(\beta,\alpha)$ with the same $s$ and minimum width $w$, so $E(T(\beta,\alpha)) = E(T(\alpha,\beta))$ and the $\alpha > 2t_1$ branch follows immediately (also checked algebraically that reflecting $\Gamma_{\alpha,\beta}$ across $x = a/2$ gives $\Gamma_{\beta,\alpha}$ identically).

---

## Part 2: Theorem T″ (Non-Isosceles Trapezoids)

### T1. One frame per trapezoid (`asym_cert.py` lines 105–108) — `✔`
- For any convex non-low escape path $\gamma$ of $K$, time-reversing $\gamma$ keeps it an escape path of $K$ of identical length and hull while reversing traversal orientation (CCW in the plain frame, `mirror=False`); reflecting $\gamma$ across a vertical line $\sigma$ (and time-reversing if needed) gives a CCW escape path of $\sigma K$ of identical length (`mirror=True`), because $\sigma R_\theta \sigma^{-1} = R_{-\theta} \in SO(2)$ preserves the escape condition.
- Hence certifying Lemma D in *either* frame (`mirror=False` or `mirror=True`) on a box proves the convex-path bound for every trapezoid in that box.

### T2. Parameter balls (`xs`, `d_box`, `lemma_d_cert.py`) — `✔`
- Checked `scripts/polygons/asym_cert.py` lines 25–31, 70–73 and `scripts/polygons/lemma_d_cert.py` lines 19–35.
- `xs(box)` computes exact rational enclosures:
  $$x_1 = \frac{b - l}{2} + u \in \left[\frac{b_0 - l_1}{2} + u_0,\; \frac{b_1 - l_0}{2} + u_1\right], \quad x_r = \frac{b - l}{2} - u \in \left[\frac{b_0 - l_1}{2} - u_1,\; \frac{b_1 - l_0}{2} - u_0\right].$$
- `d_box` passes `(ball(b0,b1), ball(l0,l1), ball(x1lo,x1hi), mirror, ball(xrlo,xrhi), ball(b0-l1, b1-l0))` into `lemma_d_cert.run` and `tr_check`. `Trap.__init__` swaps `x1, xr` when `mirror=True` before deriving `a1, b1, wa, wb`, and accesses all trapezoid geometry solely through those validated arb balls.

### T3. Non-convex box inequalities (`cons_box`, lines 46–56) — `✔`
- Verified every sign in `asym_cert.py` lines 54–55 under $y_L, y_R, y_{L'}, y_{R'}, h \ge 0$ (enforced by lines 50–53):
  - **G1′** (line 54): $(x_R - x_L) + x_1^{\max} y_L + x_r^{\max} y_R \ge b_0$ is implied by $(x_R - x_L) + x_1 y_L + x_r y_R \ge b$.
  - **G2′** (line 55): $(b_1 - l_0) h + (x_{R'} - x_{L'}) - x_1^{\min} y_{R'} - x_r^{\min} y_{L'} \ge b_0$ is implied by $(b - l) h + (x_{R'} - x_{L'}) - x_1 y_{R'} - x_r y_{L'} \ge b$.
- Exact `Fraction` coefficients match `nonconvex_cert.py`'s dual verifier across all 840 orders.

### T4. Elementary checks (`elementary`, lines 34–43) — `✔`
- **Acute base angles (line 37):** `x1lo > 0 and xrlo > 0` guarantees $x_1, x_r > 0$.
- **Minimum width 1 (line 38):** leg width is $b / \sqrt{1 + x_i^2}$; `b0 * b0 > 1 + max(x1hi, xrhi) ** 2` implies $b / \sqrt{1 + \max(x_1, x_r)^2} > 1$, so the minimum width is the height $1$.
- **Lemma L branchwise bound (lines 39–42):** expanding $b + \min(0, 1 - x_1) + \min(0, 1 - x_r) = \min(b,\; b + 1 - x_1,\; b + 1 - x_r,\; b + 2 - x_1 - x_r)$ and substituting $x_1 = (b-l)/2 + u$, $x_r = (b-l)/2 - u$, $x_1 + x_r = b - l$ yields the four exact linear branches
  $$b,\quad \frac{b+l}{2} + 1 - u,\quad \frac{b+l}{2} + 1 + u,\quad 2 + l,$$
  whose box minima are `b0`, `(b0 + l0)/2 + 1 - u1`, `(b0 + l0)/2 + 1 + u0`, and `2 + l0`. Checking `lowL > N.ZBAR` rigorously certifies Lemma L over the entire box without losing the $x_1 + x_r = b - l$ coupling.

### T5. Region coverage (`meets`, `split`, lines 112–127, 146–174) — `✔`
- Initial `Fraction` grid covers $b \in [3, 3.8]$ (step `0.1`), $l \in [0.3, b)$ (step `0.1`), $u \in [0, (b+0.1)/2)$ (step `0.05`). Every point of $R'$ satisfies $x_r \ge 0.8 \implies l \le b - 1.6 < b$ and $u \le (b - 0.3)/2 - 0.8 < (b + 0.1)/2$, so the initial grid strictly covers $R'$.
- `meets(box)` (lines 115–120) checks each of the six inequalities of $R'$ ($3 \le b \le 3.8$, $l \ge 0.3$, $u \ge 0$, $u \le (b-l)/2 - 0.8$, $u \le (b+l)/2 - 1.7$) at the box's most favourable corner; hence no box meeting $R'$ can be discarded.
- `split(box)` (lines 123–127) partitions any box into 8 exact closed octants whose union is the parent box.
- *Minor defensive code nit:* in `asym_cert.py` lines 169–170, a box that fails at `minstep` only prints `"FAILED box ..."` without incrementing a failure counter or exiting nonzero. Inspection of `results/logs/asym_cert.log` confirms 0 failures occurred (`591 -> 1395 split -> 1975 -> 56 split -> 2031, 0 to split`), but adding an explicit `failed` counter / nonzero exit on failure would harden future reruns.

### T6. Tightest non-convex box (`2.2800`) — `✔`
- Identified by scanning the `l = [0.30, 0.40]` strip at level 0 and level 1 with `asym_cert.nc_box` / `asym_cert.check`:
  - At level 0 (`0.1 × 0.1 × 0.05`), all boxes with $l \in [0.30, 0.40]$ fail `NC` (`2.2192`–`2.2537` $< \zeta$) and split to level 1 (`0.05 × 0.05 × 0.025`).
  - At level 1, boxes with $b \in [3.00, 3.20], l \in [0.30, 0.35]$ still fail `NC` (`2.2711`–`2.2775` $< \zeta$) and split to level 2 (`0.025 × 0.025 × 0.0125`), where `NC` jumps to `≥ 2.3069`.
  - The worst certified bound **`2.2800`** (`2.2800313656...`, margin `0.00174` over $\zeta \approx 2.27829$) occurs on the **level-1 boxes**
    $$[3.20, 3.25] \times [0.30, 0.35] \times [u_0, u_0 + 0.025], \quad u_0 \in \{0,\; 0.025,\; 0.05,\; 0.075,\; 0.1\},$$
    all five of which pass `D frame plain` without splitting further (`2.28003137` at $u \in [0, 0.025]$, `2.28003139`–`2.28003140` on the other four).
  - The binding visiting order on `[3.20, 3.25] × [0.30, 0.35] × [0, 0.025]` is `('F', 'Lp', 'L', 'M', 'R', 'Rp', 'T')` (the same order as Round 5's worst box).
  - Splitting `[3.20, 3.25] × [0.30, 0.35] × [0, 0.025]` once into its 8 level-2 children raises `NC` immediately to **`≥ 2.315310`** (`2.3153`–`2.3403`). Thus, exactly as in Round 5, the `0.0017` margin is purely box-relaxation slack of a coarse box that cleared $\zeta$ on its first split.

---

## Independent Verification Runs & Negative Controls

1. **`phase2_sharp_cert.py` (full rerun):**
   - Command: `.venv/bin/python scripts/proof/phase2_sharp_cert.py`
   - Result: `214 initial boxes -> 214 final; failures 0; 0 s`, `Case 3: min certified C1.u - 1 = 0.0407 over 107 boxes with beta the larger angle`, `CERTIFIED`. Matches `results/logs/phase2_sharp_cert.log` identically.
2. **S′ negative controls:**
   - Demanding `ETA = 1e-4` in `phase2_escape_cert.check_box` on band box `(57.0, 57.25, -8.5, -8.0)` fails as expected: `(False, 'lam [0.999939,1.000000] interval -90.0')`.
   - Pushing $\theta$ past $C_1$'s cone ($90^\circ + d$, margin $\approx 33.32^\circ$) by $+40^\circ$ triggers `check_c3`'s cone check failure as expected.
3. **T″ negative controls (`asym_cert.check`):**
   - Box just past $x_r = 0.8$: `(3.5, 3.5125, 0.8, 0.8125, 0.6, 0.60625)` ($x_r \in [0.7375, 0.75625]$) fails in the convex ledger as reported: `(False, 'D G1 cell 0', 2.7864)`.
   - Box just past $l + x_r = 1.7$: `(3.5, 3.5125, 0.5, 0.5125, 0.4, 0.40625)` ($l + x_r \in [1.5875, 1.61875]$) passes as reported: `(True, 'D frame plain', 2.5386)`.
4. **T″ targeted reruns (not the 90-min full 2031-box run):**
   - Re-verified the full `check()` on the 5 tightest level-1 boxes `[3.20, 3.25] × [0.30, 0.35] × [u0, u0+0.025]`, the worst order, all 8 split children, and the level-2 `b < 3.20` strip. Did not re-run the 90-minute full `asym_cert.py cert` or 2-hour `map` job; relied on full code/log audit plus the targeted box and control reruns above.

---

## Answers to Questions Outside the Proofs

1. **The claim about Gibbs's $30.8^\circ$ (`proof_thin_triangles.md` §15.6, lines 1219–1222):**
   - **Important catch:** Line 1222 states *"The rigorous version is Proposition S′ below"* directly after the bold claim about the **isosceles line past $29.62^\circ$** (*"Gibbs's 'phase 2 up to $30.8^\circ$' is not the truncated caliper beyond $29.62^\circ$"*). That overstates what Proposition S′ proves. Proposition S′ assumes $2\psi \le s \le 2g^*$ (`proof_thin_triangles.md` line 1226; `phase2_sharp_cert.py` line 60, `S1 = 59.2493`), and its Case 2 proof explicitly uses $\alpha < 2t_1(s)$ (line 1247–1248). Every isosceles triangle past $g^*$ has $s = 2g > 2g^*$ and $\alpha = \beta = g > 2t_1(2g)$, so **no isosceles triangle with $g > g^*$ is covered by Proposition S′**.
   - **Suggested fix:** Either (a) reword §15.6 line 1222 so it is explicit that the $g > g^*$ isosceles-line shortening (Gibbs's $29.62^\circ$–$30.8^\circ$ range) is `[N]` numerical evidence, while Proposition S′ rigorously proves the same mechanism along the non-isosceles boundary $\max(\alpha,\beta) = 2t_1(s)$ up to the endpoint $g^*$; or (b) extend Proposition S′ across $s > 2g^*$ to cover $(g^*, g^* + 1^\circ]$ rigorously if you want the Gibbs statement proved.
   - **Fairness & wording:** Calling Gibbs's $30.8^\circ$ a coarse numerical boundary is fair given a $10^{-6}$–$10^{-5}$ gap, and §15.6 cleanly states *"the optimum past $g^*$ is open"*. One small tweak on line 1221: change *"shorter by about $10^{-6}$–$10^{-5}$"* to *"shorter by at least $10^{-6}$–$10^{-5}$ (already for a simple chord cut)"*, since the chord cut only gives an upper bound on the optimal length.

2. **Sharpness of Theorem P's other edges (`proof_thin_triangles.md` §15.7, lines 1264–1266):**
   - Lines 1264–1266 themselves are clear and accurate, except for two small polish items:
     - Explicitly add one clause noting that the isosceles ray $g > g^*$ ($s > 2g^*$) is not covered by Proposition S′ (consistent with Question 1 above).
     - **Stale Round-4 paragraph right above §15.6:** §15.5 lines 1204–1205 still says *"Sharpness is not claimed. ... Just outside $\max(\alpha,\beta) = 2t_1(s)$ ... whether $E < L(s)$ there is not settled here."* Update that bullet to point forward to §15.7 (Proposition S′) so §15.5 does not contradict §15.7.

3. **Scope of Theorem T″ (`proof_thin_triangles.md` §13, lines 1014–1018):**
   - Yes, the *Scope* paragraph makes it clear that the region is a sufficient condition chosen from a coarse map, conservative along $l + x_r = 1.7$, and not the method's limit.
   - Two minor polish items in §13:
     - **Stale Round-5 sentence:** lines 978–980 (end of Theorem T′) still say *"The asymmetric (three-parameter) family and Lean versions of the box certificates are not done ... neither has been attempted."* Update to note that the asymmetric family is now Theorem T″ below (leaving only the Lean export of the box certificates undone).
     - On line 1017–1018, when comparing $x_1 = x_r$ against Theorem T′, also mention the upper-base difference ($b \le 3.8$ in T″ vs. $b \le 3.9$ in T′ and $b \ge 3.833$ in Corollary G).

---

## Minor Polish List

1. **§15.6 line 1222 (`proof_thin_triangles.md`):** Clarify that Proposition S′ proves sharpness along $\max(\alpha,\beta) = 2t_1(s)$ for $2\psi \le s \le 2g^*$ and does not cover the isosceles ray $g > g^*$ ($s > 2g^*$), where the chord test remains `[N]` (or extend S′ to $g > g^*$). Also soften *"shorter by about $10^{-6}$–$10^{-5}$"* to *"shorter by at least $10^{-6}$–$10^{-5}$"* (line 1221).
2. **§15.5 lines 1204–1205 (`proof_thin_triangles.md`):** Update the stale *"Sharpness is not claimed"* bullet to reference Proposition S′ (§15.7).
3. **§13 lines 978–980 (`proof_thin_triangles.md`):** Update the stale *"The asymmetric (three-parameter) family ... neither has been attempted"* sentence to point to Theorem T″.
4. **§13 lines 1010–1011 (`proof_thin_triangles.md`):** Optionally note (matching the Round-5 note) that the worst NC bound `2.2800` is on the level-1 box `[3.20, 3.25] × [0.30, 0.35] × [0, 0.025]` (order `F, L′, L, M, R, R′, T`), and splitting once raises it to `≥ 2.3153`.
5. **`scripts/polygons/asym_cert.py` lines 169–170:** Track `failed` boxes and exit nonzero if `failed > 0`, rather than only printing `"FAILED box"`.
