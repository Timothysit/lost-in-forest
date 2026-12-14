# Independent Review Notes, Round 5: Theorem T′ (Isosceles Trapezoid Family)

Review of Theorem T′ (`proof_thin_triangles.md` §13 lines 951–980, `scripts/polygons/region_d_cert.py`, `scripts/polygons/region_nc_cert.py`, the updated `scripts/polygons/lemma_d_cert.py`, and their logs in `results/logs/`), keyed to `REVIEW_GUIDE_5.md`.

**Overall verdict:** **Theorem T′ is mathematically sound — ✔ across all items R1–R5.** Both box certificates, the unchanged 19-point certificate, and all three negative controls were independently re-run and reproduced the committed results identically. The worst non-convex bound (`2.278812 > ζ`) was identified as an unsplit `0.1 × 0.1` box (`[3.6, 3.7] × [0.3, 0.4]`), purely coarse-box relaxation slack rather than tightness near $\zeta$. There are **no theorem-breaking errors**.

---

## 1. Item-by-Item Verdicts (R1–R5)

### **R1. The convex box certificate (`region_d_cert.py`, `lemma_d_cert.py`)** — **✔**
- **Ball propagation (`region_d_cert.py` lines 18–20, 34–35; `lemma_d_cert.py` lines 59–106, 153–245):** **✔**
  - `ball(lo, hi)` builds exact 100-bit `arb` enclosures from `Fraction` endpoints; `b`, `l`, `b - l`, and `x1 = xr = (b - l)/2` all enclose the true parameter ranges over `[b0, b1] × [l0, l1]`.
  - Every trapezoid-dependent quantity in `Trap`, `rel`, `status`, `events`, `window`, `circ_cell`, `phi_cell`, and `tr_check` is computed from those `arb` balls—no centre-point float is substituted for a trapezoid parameter.
  - Checked `rel()` and `status()` specifically for wide-ball offsets `PI + a1`, `PI - b1`: `lo(ya)` and `up(yb)` enclose the full shifted range across both the source cell `[a, b]` and the offset ball `o` (total width $\le 0.06 \ll 2\pi$, so wraparound produces at most two intervals and `status()` returns `"?"` whenever a box straddles a position cell).
  - Checked `circ_cell()` with wide-ball `kap = l / b`: `rl * ETAW.cos() > kap` (line 233) verifies `cos(ETAW) > kap.upper()`, and `up(lhs - rhs)` (line 241) evaluates at `kap.upper()`, hence holds for every true $\kappa$ in the box.
- **Closed-form leg weights (`lemma_d_cert.py` lines 64–76):** **✔** Derived from scratch for $\cot a_1 = x_1 > 0$, $\cot b_1 = x_r > 0$, $x_1 + x_r = b - l$, $H_1 = b/(b - l)$:
  $$\frac{1}{H_1} = \frac{b - l}{b},\qquad \frac{p_1}{H_1} = \frac{\sqrt{1 + x_1^2}}{b},\qquad \frac{q_1}{H_1} = \frac{\sqrt{1 + x_r^2}}{b},\qquad \kappa = 1 - \frac{1}{H_1} = \frac{l}{b}.$$
  Verified directly that $\frac{b-l}{b}(1,0) + \frac{\sqrt{1+x_1^2}}{b}(-\cos a_1, -\sin a_1) + \frac{\sqrt{1+x_r^2}}{b}(-\cos b_1, \sin b_1) = \frac{1}{b}(b - l - x_1 - x_r, 0) = (0, 0)$.
- **Shorter-sum `delta` rewrite (`lemma_d_cert.py` lines 167–175):** **✔** For every *true* trapezoid $(b, l)$ in the box, both strip weights and $T_1$ weights sum to $0$, so $\sum_{\text{pat}=\text{"R"}} (w_T - w_S) u(o) = -\sum_{\text{pat}=\text{"P"}} (w_T - w_S) u(o)$ identically. Enclosing the shorter side (1 or 2 terms instead of 3) is therefore a valid enclosure of the true $\delta(b, l)$ for every $(b, l)$ in the box.
- **Independent balls for `x1`, `xr`, `bml`:** **✔** Every true tuple `(b, l, (b-l)/2, (b-l)/2, b-l)` lies in the Cartesian product of the balls passed to `Trap`, so treating them independently only enlarges the set certified.
- **Per-box Lemma P and fallback cells (`region_d_cert.py` lines 44–54):** **✔** `gam["G1"]` (from `G1` cell 0) and `gam["G4"]` (from `G4` last cell) are computed per box `tr`; `L.tr_check(tr, g, zn)` checks all 7 non-antipode direction families over the box `tr` and computes $D$ from that box's `gam`; any uncovered remainder `D < width` runs fallback cells `L.run((tr, zn, i, h, K, t[2]))` on the same box `tr`.
- *Minor technical note (does not affect Theorem T′):* `lo(x) = float(x.lower())` and `up(x) = float(x.upper())` (`lemma_d_cert.py` lines 44–47) convert 100-bit `arb` endpoints to 53-bit IEEE float via round-to-nearest (possible $\sim 10^{-16}$ inward rounding, plus one float multiply `mass * up(n)` at line 180). Against margins of $\sim 10^{-2}$ (14 orders of magnitude larger), this has zero practical impact, though keeping `arb` endpoints or nudging by `math.nextafter` (or `*(1 ± 1e-14)`) would make even the $10^{-16}$ layer strictly outward-rounded.

### **R2. The non-convex relaxation (`region_nc_cert.py`, `cons_box`)** — **✔**
- **Validity of G1′ and G2′ (`region_nc_cert.py` lines 20–29):** **✔** For any $(b, l) \in [b_0, b_1] \times [l_0, l_1]$ with $x_1 = x_r = (b - l)/2$, we have $x_{1,\min} = (b_0 - l_1)/2 \le x_1 \le (b_1 - l_0)/2 = x_{1,\max}$, $b - l \le b_1 - l_0$, and $b \ge b_0$. Since $y_L, y_R, y_{L'}, y_{R'}, h \ge 0$:
  - G1 $\implies (x_R - x_L) + x_{1,\max} y_L + x_{1,\max} y_R \ge (x_R - x_L) + x_1 y_L + x_r y_R \ge b \ge b_0$ (G1′).
  - G2 $\implies (b_1 - l_0) h + (x_{R'} - x_{L'}) - x_{1,\min} y_{R'} - x_{1,\min} y_{L'} \ge (b - l)h + (x_{R'} - x_{L'}) - x_1 y_{R'} - x_r y_{L'} \ge b \ge b_0$ (G2′).
  All other constraints (`y >= 0`, `y <= h`, `xT >= 0`, `0 <= h <= HBAR`) match `nonconvex_cert.py` lines 58–63 identically.
- **Monkeypatch (`region_nc_cert.py` line 34):** **✔** `N.certify` looks up `constraints` dynamically in `nonconvex_cert`'s module globals. Each `Pool` worker executes one `box_job` sequentially (no concurrency hazard), and passing `(None, None, None)` guarantees any unpatched call would immediately fail with `TypeError`.

### **R3. Region coverage (`region_nc_cert.py` lines 44–62, 74–75; `region_d_cert.py` lines 63–72, 85–86)** — **✔**
- **Initial grid & splits:** **✔** All grid coordinates are exact `Fraction`s. With `B0 = 3`, `B1 = 3.9`, `step = 0.1`, `[b, min(b + step, B1)]` partitions `[3, 3.9]` exactly into 9 strips. On each strip, `while l < b + step - SLOPE` stops only once `l_next >= b + step - 1.6 >= b_hi - 1.6`, covering `[0.3, b_hi - 1.6]` including the slanted edge $l = b - 1.6$. `inside(box)` (`l0 <= b1 - 1.6 and l1 >= 0.3 and b0 <= 3.9 and b1 >= 3`) is exact for rectangle intersection with $R$, and 4-way splits partition the parent box cleanly.
- **Overhanging boxes:** **✔** Along the slanted edge, an unsplit `0.1 × 0.1` box has `l0 <= b1 - 1.6 = b0 - 1.5`, so `l1 <= b0 - 1.4`, giving $b_0 - l_1 \ge 1.4 > 0$ and $x_{1,\min} \ge 0.7 > 0$. Both certificates remain completely well-defined (`atan2(1, x1) ∈ (0, π/2)`, $H_1$ finite) and certifying a superset box is strictly conservative for `box ∩ R`.

### **R4. Elementary parts (`proof_thin_triangles.md` §13 lines 957–960)** — **✔**
- **Minimum width $= 1$:** **✔** Since $l \ge 0.3 > 0$, $x_1 = (b - l)/2 < b/2$, so $b^2 - (1 + x_1^2) > \frac34 b^2 - 1 \ge 5.75 > 0$ (in fact $w_{\text{leg}} = b/\sqrt{1 + x_1^2} \ge 1.786 > 1$ across the entire region).
- **Lemma L:** **✔** For isosceles trapezoids, $b + 2\min(0, 1 - x_1)$ gives $2 + l \ge 2.3 > \zeta$ when $x_1 \ge 1$, and $b \ge 3 > \zeta$ when $x_1 < 1$ (and covers 1-segment paths with $h = 0$).
- **Acute base angles & height bound:** **✔** $x_1 = (b - l)/2 \ge 0.8 > 0 \implies a_1 = b_1 \le 51.34^\circ < 90^\circ$ (straight-down sliding in $T_1$ holds everywhere), and $h < \zeta/(1 + \sqrt2) = 0.9437 < 1 = w$ for Lemma NC's placements.

### **R5. Link to Corollary G (`proof_thin_triangles.md` §13 lines 952–954)** — **✔**
- For every isosceles trapezoid with $b \ge 3.833$ and $l \ge 0$ (minimum width $1$ since $\frac34 b^2 - 1 > 0$), the top midpoint $V = (b/2, 1) \in K \cap L_2$ has $x = y = b/2 \ge 1.9165 > \cot 2\phi = 1.5260$, and $xy - 1 \ge (x + y)\cot 2\psi \iff b \ge 2\cot\psi = 3.83292\dots < 3.833 < 3.9$.
- Corollary G therefore overlaps Theorem T′ on $[3.833, 3.9]$ with no gap at $b = 3.9$.

---

## 2. Independent Reruns, Worst Box Identification, and Negative Controls

All three certificates and all three negative controls were re-run locally from the repository root:

| Check | Result | Matches log / expected? |
|---|---|---|
| `lemma_d_cert.py 0.004 150` | `19 of 19 trapezoids certified` (56 s) | **✔** Identical margins to round 3 |
| `region_d_cert.py 0.1 0.0125 0.01 60` | `128 -> 64 -> 189 -> 12 -> 201 boxes, 0 to split` (81 s) | **✔** Identical to `region_d_cert.log` |
| `region_nc_cert.py 0.1 0.0125` (with box tracking) | `138 -> 24 -> 162 boxes`, worst bound `2.278812 > ζ` (374 s) | **✔** Identical to `region_nc_cert.log` |
| Neg. control: convex `(2.4, 2.4125, 1.5, 1.5125)` | `False` (`G1 cell 0: switch with c <= 0 (c >= -1.24)`) | **✔** Fails as expected |
| Neg. control: convex `(3.0, 3.0125, 1.8, 1.8125)` | `False` (`G1 cell 0: switch with c <= 0 (c >= -1.24)`) | **✔** Fails as expected |
| Neg. control: non-convex `(2.4, 2.4125, 0.3, 0.3125)` | `False`, bound `2.263287 < ζ` (`F L Lp M T R Rp`) | **✔** Fails as expected |

**Worst non-convex box identified:**
- The worst bound `2.278812` (`exact = 2.278811781`, `ZBAR = 2.278291641`, margin `+5.201e-04`, float optimum `2.278820963`) occurs on the **unsplit `0.1 × 0.1` box `[3.6, 3.7] × [0.3, 0.4]`**, at visiting order **`(F, Lp, L, M, R, Rp, T)`**.
- Next worst boxes: `[3.7, 3.8] × [0.3, 0.4]` (`2.284442`), `[3.8, 3.9] × [0.3, 0.4]` (`2.290072`), and then the split `0.05 × 0.05` boxes along `l ∈ [0.3, 0.35]` (`2.292216+`).
- Splitting `[3.6, 3.7] × [0.3, 0.4]` once into four `0.05 × 0.05` sub-boxes raises the worst bounds to `2.325997`, `2.328812`, `2.373182`, and `2.375997` (minimum margin `+0.0477`), confirming that `2.2788` is purely coarse-box relaxation slack on an unsplit `0.1 × 0.1` box.

---

## 3. Questions Outside the Proof

1. **Statement of scope:** Clear as written. Theorem T′ states `3 ≤ b ≤ 3.9, 0.3 ≤ l ≤ b − 1.6`, and line 977 cleanly separates `b ∈ [2.6, 3)` as uncertified floating-point evidence.
2. **Combined statement:** Reads unambiguously as Theorem T′ (`3 ≤ b ≤ 3.9`) plus Corollary G (`b ≥ 3.833`), not as a separate unproved claim. *(Optional note: for $b \ge 3.833$, Corollary G actually covers all $0 \le l \le b$, not just $0.3 \le l \le b - 1.6$.)*
3. **Asymmetric 3-parameter family & Lean box certificates:** The disclaimer at line 978 is clear and honest. In the paper write-up, adding one sentence noting that both are straightforward engineering extensions of the same box-splitting architecture (a 3-D box grid in $(b, l, x_1)$ and exporting the rational LP certificates to Lean as done for Theorem T) rather than new mathematical obstacles will preempt referee questions.
