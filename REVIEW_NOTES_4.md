# Independent Review Notes, Round 4: Theorem P (Past the Corner Boundary)

Review of Theorem P (`proof_thin_triangles.md` §14–§15, `scripts/proof/phase2_escape_cert.py`, `scripts/proof/phase2_fivepoint.py`, and `lean/LeanCert/{IdentitiesP,AnglesP,MainP}.lean`), keyed to `REVIEW_GUIDE_4.md`.

**Overall verdict:** **Theorem P is mathematically sound.** All analytic steps (the tilted truncated caliper geometry, length identity, $c \ge 0$, the 6 exact end identities, the exact scalene corner state, the window monotonicity, and the migration mass bound) check out, both Python certificates were re-run and pass cleanly (with negative control verified), and the Lean 4 proofs (`IdentitiesP.lean`, `AnglesP.lean`, `MainP.lean`) compile with only the stated axioms. There are **no theorem-breaking errors**—only a few small exposition/formalization polish items listed below.

---

## 1. Item-by-Item Verdicts (R1–R8)

### **R1. Escape certificate and its use of exact zeros (§15.2, `phase2_escape_cert.py`)** — **✔**
- **Six exact end identities (`proof_thin_triangles.md` lines 1086–1091):** **✔** All six checked from scratch:
  1. $I_1$ left ($-90^\circ$, $(A, C_2, C_1)$): $A\cdot u_{-90^\circ} = 0$, $C_1\cdot u_{90^\circ-\beta} = (1+k)/(2\cos\alpha)$ (via `cut_dir_q`), $C_2\cdot u_{90^\circ+\alpha} = (1+k-a\sin s)/(2\cos\beta)$ (via `cut_dir_p`), summing to $1$ by `atom_equation`.
  2. $I_1$ right ($t_1$, $(A, B, B)$): $a\cos t_1 + 0 + 0 = 1$.
  3. $I_2$ left ($90^\circ - s$, $(C_1, B, B)$): $C_1\cdot u_{90^\circ-s} = 1$ since $C_1 \in \ell_1$.
  4. $I_2$ right ($90^\circ + s$, $(C_2, A, A)$): by balance, $p u_{270^\circ+s+\alpha} + q u_{270^\circ+s-\beta} = -u_{90^\circ+s}$, giving $(C_2 - A)\cdot u_{90^\circ+s} = 1$ since $C_2 \in \ell_2$.
  5. $I_3$ left ($180^\circ - t_1$, $(B, A, A)$): by balance, $A\cdot(-u_{180^\circ-t_1}) = a\cos t_1 = 1$.
  6. $I_3$ right ($270^\circ$, $(B, C_2, C_1)$): identical to Identity 1.
- **Global validity of vertex lower bounds:** **✔** By definition $h(t) = \max_{P\in\Gamma} P\cdot u_t \ge X\cdot u_t$ for every $X \in \Gamma$ and every $t \in \mathbb{R}$, regardless of normal cones; since $p, q > 0$, $F(\theta) \ge F_{\text{struct}}(\theta) = Q\cdot u_\theta$ globally. `Q_of` (`phase2_escape_cert.py` line 74) correctly rotates $V_2$ by $-(\pi+\alpha)$ and $V_3$ by $-(\pi-\beta)$.
- **Arc windows (`proof_thin_triangles.md` lines 1084–1085):** **✔** On $[t_1, 90^\circ - s]$, $(\text{arcB}, B, B)$ gives $1 + 0 + 0 = 1$; on $[90^\circ + s, 180^\circ - t_1]$, $(\text{arcA}, A, A)$ gives $1 + A\cdot(u_\theta + p u_{\theta+\pi+\alpha} + q u_{\theta+\pi-\beta}) = 1$ by balance. Both hold identically even on boxes slightly overlapping the region boundary (only need $t_1 \le 90^\circ - s$ and $p, q > 0$).
- **Factored sign test (`phase2_escape_cert.py` lines 132–139):** **✔** $u_\theta - u_x = 2\sin\frac{\theta-x}{2}\,u_{(\theta+x)/2 + 90^\circ}$ is exact. All three intervals $I_1, I_2, I_3$ have lengths $\le 118.5^\circ < 360^\circ$, so for $\theta = x_L + \lambda\,\text{ln}$ ($\lambda \in [0, 1]$):
  - $(\theta - x_L)/2 = \lambda\,\text{ln}/2 \in [0^\circ, 60^\circ] \implies \sin \ge 0$, so `dot(QL, u(xL + lam * ln / 2 + PI / 2)) > 0` (line 135) implies $F_{\text{struct}}(\theta) \ge 1$.
  - $(\theta - x_R)/2 = -(1 - \lambda)\,\text{ln}/2 \in [-60^\circ, 0^\circ] \implies \sin \le 0$, so `dot(QR, u(xR - (1 - lam) * ln / 2 + PI / 2)) < 0` (line 136) implies $F_{\text{struct}}(\theta) \ge 1$.
- **Coverage & rerun:** **✔** `in_region()` uses monotonicity of $4 t_1(s) - s$ (max at $s = 2\psi$ is $4\phi - 2\psi = 11.36^\circ < 12^\circ$, and $2g^* = 59.249135^\circ < 59.2493^\circ = S_1$). Re-ran `scripts/proof/phase2_escape_cert.py 0.25 1.0`: `218 initial boxes -> 218 final boxes; failures 0; 0 s`. Negative control with `ETA = 0.0001` cleanly fails right at the exact zero (`lam [0.999939, 1.000000]`). *(Note: `h_low()` lines 87–91 uses strict `arb` bounds `nub > lo and nub < hi` and `tt > lo and tt < hi`, guaranteeing every sampled point and whole-arc bound lies strictly inside the arc for all parameters in the box.)*

### **R2. Corner state and block separation (§15.3 lines 1105–1119)** — **✔**
- **Corner states:** **✔** With $\mu_s = 2\sin s$, $q\mu_s = 2\sin\alpha$ and $p\mu_s = 2\sin\beta$. Starting from $d_1 = (-\cos s, \sin s)$, removing $Z_q = 2\sin\alpha(\sin\beta, \cos\beta)$ yields $X = (-\cos(\alpha-\beta), -\sin(\alpha-\beta)) = u(180^\circ + \alpha - \beta)$ (exact unit vector for every split $s = \alpha + \beta$), and removing $Z_p = 2\sin\beta(-\sin\alpha, \cos\alpha)$ yields $d_2 = (-\cos s, -\sin s)$ (also proved in `IdentitiesP.lean`: `corner_X`, `corner_d2`).
- **Walk blocks & separation:** **✔** Verified all 9 pieces in $[-90^\circ, 270^\circ]$:
  - A-window $= [-90^\circ+\alpha, -t_1-\beta] \cup [-90^\circ+s+\alpha, \alpha-t_1]$ (starts $> -90^\circ$ since $\alpha > 0$, ends $\le t_1 \iff \alpha \le 2 t_1$).
  - B-window $= [180^\circ+t_1-\beta, 270^\circ-\alpha-2\beta] \cup [180^\circ+t_1+\alpha, 270^\circ-\beta]$ (starts $\ge 180^\circ - t_1 \iff \beta \le 2 t_1$, ends $< 270^\circ$ since $\beta > 0$).
  - Corner atoms $90^\circ - \beta < 90^\circ + \alpha$ lie strictly between $90^\circ - s$ and $90^\circ + s$ since $\alpha, \beta > 0$.
  - Exact separation condition: $\max(\alpha, \beta) \le 2 t_1(s)$.

### **R3. Window argument with $\phi \to t_1$ (§15.3 lines 1115–1124)** — **✔** (one 1-line exposition addition)
- **Start states & role of $2\sin t_1 = \cos s$:** **✔** $V_{\text{A-win}} = -\int_{90^\circ+s}^{180^\circ-t_1} u(t)\,dt = (-\sin t_1 + \cos s, -\cos t_1 + \sin s) = (\sin t_1, -\cos t_1 + \sin s)$ using $2\sin t_1 = \cos s$, so $R(t_1) = (0, \sin s) - V_{\text{A-win}} = (-\sin t_1, \cos t_1) = u_{t_1}^\perp$, and at the end of the A-arc $R(180^\circ - t_1) = (-\sin t_1, -\cos t_1)$ (unchanged to the start of the B-window since $\beta \le 2 t_1$).
- **Span and $\theta \ge 180^\circ$:** **✔** B-window spans $(270^\circ - \beta) - (180^\circ + t_1 - \beta) = 90^\circ - t_1 < 90^\circ$; for $\theta \ge 180^\circ$, $-\sin s\sin\theta \ge 0$ and $\sigma - \theta \in [0^\circ, 90^\circ - \beta) \subset [0^\circ, 90^\circ)$, giving $g(\theta) \ge 0$ and $g(180^\circ) > 0$.
- **Stretch below $180^\circ$ ($[180^\circ + t_1 - \beta, 180^\circ]$):** **✔** Left-end value is $g(180^\circ + t_1 - \beta) = \sin(2 t_1 - \beta) \ge 0$.
  - *Exposition addition (`proof_thin_triangles.md` line 1121):* Explicitly note why the $q$-piece does not end before $180^\circ$: since $\frac{d}{ds}(s + 2 t_1(s)) = 1 - \frac{\sin s}{\sqrt{1 - \frac14\cos^2 s}} > 0$, on $s \in [2\psi, 2g^*]$ we have $s + \beta \le s + 2 t_1(s) \le 3 g^* = 88.874^\circ < 90^\circ$, so $\mathrm{hi}_q = 270^\circ - s - \beta \ge 181.126^\circ > 180^\circ$ (no breakpoint falls inside $[180^\circ + t_1 - \beta, 180^\circ]$).
- **A-window:** **✔** Follows by $\sigma \circ \text{reverse}$ ($T(\alpha, \beta) \leftrightarrow T(\beta, \alpha)$).

### **R4. Length identity, $c \ge 0$, and `IdentitiesP.lean` (§15.1 lines 1065–1075)** — **✔** (one small link-formula recommendation)
- **Length identity:** **✔** `IdentitiesP.chain_length` and `IdentitiesP.length_identity` prove $r_1 + r_2 - (C_2 - C_1)\cdot u(d) = 2\sin s - a\cos s$ and $2\tan t_1 + (2\sin s - a\cos s) = 2\sin s$, giving $\operatorname{len}\Gamma = L(s)$ whenever $r_1, r_2 \ge 0$ and $C_2 - C_1 = -c\,u(d)$ with $c = -(C_2 - C_1)\cdot u(d) \ge 0$.
- **Connection between `cut_offset` / `c_nonneg_criterion` and $c = -(C_2 - C_1)\cdot u(d) \ge 0$:** **✔** Mathematically true, though **one small link is currently implicit** in both `proof_thin_triangles.md` (line 1072) and `IdentitiesP.lean`:
  - `C1_on_cut` and `C2_on_cut` establish $(C_2 - C_1) \perp u(90^\circ + d)$, so $C_2 - C_1$ is parallel to $u(d)$.
  - `cut_offset` and `c_nonneg_criterion` prove $\Delta := u(90^\circ + d)\cdot P - k \ge 0$.
  - The missing 1-line identity connecting $\Delta \ge 0$ to $c = -(C_2 - C_1)\cdot u(d) \ge 0$ is
    $$-(C_2 - C_1)\cdot u(d) = \frac{\sin 2s}{\sin 2\alpha \sin 2\beta}\,\big(u(90^\circ + d)\cdot P - k\big)$$
    (since $C_1 = P - \frac{\Delta}{\sin 2\alpha} d_1$ and $C_2 = P + \frac{\Delta}{\sin 2\beta} d_2$, and $\frac{\sin 2s}{\sin 2\alpha\sin 2\beta} > 0$ for $2s \in (110^\circ, 118.5^\circ)$ and $2\alpha, 2\beta \in (43^\circ, 67^\circ)$).
  - *Recommendation:* State this proportionality factor explicitly at line 1072 (and optionally add a 5-line lemma `cut_len_eq` in `IdentitiesP.lean`) so the Lean file closes the loop directly from `c_nonneg_criterion` to `-(C2 - C1)·u(d) ≥ 0` and `|C2 - C1| = -(C2 - C1)·u(d)`.

### **R5. Migration lemma's bound (§15.4 lines 1131–1133)** — **✔**
- Under $\nu_s$, the early states (while $P_1 \subseteq \mathcal{A}$ is removed, before $F$) and late states (pending $S_1 \subseteq \mathcal{B}$, after $T$) are bounded by the scalar mass of a sector, $(1 + p + q)(\frac{\pi}{2} - t_1(s) - s)$, exactly as in Lemma 5.1 (§5).
- Since $\frac{d}{ds}(s + t_1(s)) = 1 - \frac{\sin s}{2\sqrt{1 - \frac14\cos^2 s}} > 1 - \frac{1}{\sqrt 3} > 0$, $W(s) = \frac{\pi}{2} - t_1(s) - s$ is strictly decreasing in $s$ ($W(s) \le W(2\psi) = 0.318888$), while $p + q \le \sec(s/2) \le \sec(g^*) = 1.150406$.
- Their product gives the fully analytic crude bound $(1 + \sec g^*) W(2\psi) = 0.68574 < 0.686 < 1$ (and the tighter max at $2\psi$ is $0.67858$).

### **R6. Non-convex step, five-point exclusion, and Lean (§15.4–§15.5)** — **✔**
- **Height bound:** Since $L'(s) = -2(1 - \cos s - \frac{a}{2}\sin s) \le 0$ for $s \ge 2\psi$, $L(s) \le L(2\psi) = \zeta$, so $h < L(s)/(1 + \sqrt2) \le \zeta/(1 + \sqrt2) = 0.9437 < 1 = w$. Both placements of §6 carry over unchanged.
- **Region containment:** On $R_P$, $s \ge 2\psi \implies t_1(s) \le \phi \implies \alpha, \beta \le 2\phi$, and $s \le 4 t_1(s) \implies s \le 2g^* = 59.249135^\circ < 59.25^\circ$, with $\cot s \ge \cot(2g^*) = 0.5950 \ge 0.55$.
- **Angle certificate (`phase2_fivepoint.py`):** Re-ran `scripts/proof/phase2_fivepoint.py 1.0`: `57 cells in 6s; worst certified lower bound 2.418174 > zeta_up 2.278292`. Certifies `chain > ZETA_UP > ζ ≥ L(s)` (stronger than needed).
- **Lean (`AnglesP.lean`, `MainP.lean`, `IdentitiesP.lean`):**
  - Live `#print axioms` confirms: all 12 theorems in `IdentitiesP.lean` depend **only** on `[propext, Classical.choice, Quot.sound]`; `LIF.P.five_point_exclusion_P_angles` and `LIF.five_point_exclusion_P` depend on `[propext, Classical.choice, Quot.sound, LIF.checkAllP_true._native.native_decide.ax_1_1]` (no `sorry`, no other axioms).
  - Audited `AnglesP.lean` line-by-line: `five_point_exclusion_P_angles` faithfully proves `L(s) < chain` for every triangle in $R_P$, every one of the 14 exceptional orders, and every configuration with $h \le L(s)/(1 + \sqrt2)$, with zero outside numeric assumptions (proving `t1 ≤ φ`, `cot s ≥ 0.55`, and `L(s) ≤ 2.29` internally).
- **One-segment case (line 1126):** $\cot\alpha + \cot\beta \ge 2\cot(s/2) \ge 2\cot(g^*) = 3.5173 > L(s)$. **✔**

### **R7. Imported lemmas (§15.4 lines 1141–1142)** — **✔**
- Spot-checked with $C = L(s)$ in place of $\zeta$:
  - T–D Prop. A.1 uses only continuity, positive homogeneity, and hull-monotonicity of $\Phi$ (gives a standard minimizer with $\operatorname{len}\eta < L(s)$).
  - Lemma A.6′ (`Lambda.lean`), T–D Lemmas A.4, A.5, and Lemma A.9 (`Order.lean`) use no length constant at all.
  - T–D Lemma A.7 uses only $\operatorname{len}\eta < C = L(s)$ to give $h < L(s)/(1 + \sqrt2) < 1 = w$.

### **R8. Upper-bound geometry (§15.1 lines 1052–1079)** — **✔**
- All segment lengths and arc spans are valid: $|AT_1| = |T_1'B| = \tan t_1 > 0$; arc spans $\pi/2 - s - t_1 \ge 15.94^\circ > 0$; $r_1, r_2 > 0$ certified on all 218 boxes; $c \ge 0$ proved analytically (with $c > 0$ for $s > 2\psi$ and $c = 0, C_1 = C_2$ at $s = 2\psi$).
- Consecutive outward normals $t_1 < 90^\circ - s < 90^\circ + d < 90^\circ + s < 180^\circ - t_1 < 270^\circ$ are strictly increasing CCW (since $2\alpha, 2\beta \in (43.7^\circ, 66.5^\circ)$), so $\Gamma$ is a convex CCW chain with single gap $BA$ and normal cones in the exact stated order.

---

## 2. Questions Outside the Proof

1. **Sharpness:** The write-up does **not** overclaim sharpness for Theorem P anywhere. §14 discusses the ledger failing outside $\max(\alpha,\beta) \le 2 t_1(s)$ strictly as a property of $\nu_s$, and Theorem P (§15) states only the sufficient condition. Adding one brief sentence in §15.5 explicitly noting that sharpness of $\max(\alpha,\beta) \le 2 t_1(s)$ is not claimed would reinforce this.
2. **End of the region ($29.62^\circ\text{–}30.8^\circ$):** Both §14 (lines 1028–1031) and §15.5 (lines 1157–1158) clearly explain that Theorem P stops at $g^* = 29.62^\circ$ while Gibbs's phase 2 continues to $\approx 30.8^\circ$ and would need a different measure beyond $g^*$. Adding the explicit phrase *"remains open"* at line 1158 makes it completely unmistakable.
3. **Novelty:** Web/arXiv checks (and `NOVELTY.md`) turn up no prior proof for the truncated-caliper phase (isosceles or scalene), nor any closed-form formula $L(s) = \pi - 2s - 2t_1 + 2\sin s$, nor any prior exact non-Zalgaller optimum on scalene triangles. Gibbs (viXra 1607.0015, 2016) is the right antecedent to credit for numerically observing the isosceles Phase-2 truncated caliper.
4. **Wording (§14 vs. §15):** §14 clearly reads as `[N]` numerical background leading to Conjecture P, while §15 is self-contained as the proof. One small cleanup: at line 1059 (§15.1), change *"the corner state of §14 step 3"* to *"the corner state of 15.3"* so §15's proof does not back-reference the `[N]` exploration section.

---

## 3. Small Edits / Polish List

1. **Explicit $c \leftrightarrow \Delta$ link (R4):** At `proof_thin_triangles.md` line 1072, display the 1-line proportionality $c = \frac{\sin 2s}{\sin 2\alpha\sin 2\beta}(u(90^\circ+d)\cdot P - k)$ (and optionally add `cut_len_eq` in `IdentitiesP.lean` to link `c_nonneg_criterion` directly to `-(C2 - C1)·u(d) ≥ 0`).
2. **Explicit $q$-piece end bound (R3):** At `proof_thin_triangles.md` line 1121, note $\mathrm{hi}_q = 270^\circ - s - \beta \ge 270^\circ - 3g^* = 181.13^\circ > 180^\circ$ so no breakpoint falls inside $[180^\circ + t_1 - \beta, 180^\circ]$.
3. **Tiny rounding nit:** $2g^* = 59.249135^\circ$ rounds to **`59.2491°`**, not `59.2492°` (`proof_thin_triangles.md` line 1046, `phase2_escape_cert.py` line 174, `phase2_fivepoint.py` line 3; all upper bounds `59.2493°` and `59.25°` remain strictly safe).
4. **Cross-reference & clarity (§15):** Change `§14 step 3` → `15.3` at line 1059, and explicitly write that $(g^*, 30.8^\circ)$ remains open (and sharpness of Theorem P's boundary is not claimed) at line 1158.
