# Independent Review Notes, Round 2: Propositions C & S, Lemma A.6′, T–D Audit, Round-1 Fixes

Review of the new material in `proof_thin_triangles.md` (§7, §9, §10), `lean/LeanCert/Lambda.lean`, `corner_slack_cert.py`, and `corner_slack_iv.py`, keyed to `REVIEW_GUIDE_2.md`.

**Overall verdict:** All three new results (**Proposition C**, **Proposition S**, and **Lemma A.6′** + `Lambda.lean`), the T–D A.4–A.7 audit, and all round-1 fixes are **mathematically sound**. Only **one minor notation typo** in Proposition S Case 3 and **three small rigor-hardening fixes** in `corner_slack_iv.py` remain before circulating.

---

## 1. Actionable Edits (Prioritized)

### Fix 1 (Must fix — R2.3): Typo in Proposition S, Case 3
- **Location:** `proof_thin_triangles.md` §9, line 422.
- **What is wrong:** Under **Case 3: `t + π − β ∈ I`**, line 422 writes `θ ≡ t ∈ (φ + β, φ + β + ε)`. From $t + \pi - \beta \in (\phi, \phi + \varepsilon) \pmod{2\pi}$, it is actually **$\theta \equiv t + \pi$** (not $\theta \equiv t$) that lies in $(\phi + \beta, \phi + \beta + \varepsilon)$.
- **Why the proof is unaffected:** Because $\operatorname{width}(t) = \operatorname{width}(t + \pi)$, Fact (W) still gives $F(t) \ge \operatorname{width}(\theta) \ge (C - B)\cdot u_\theta$.
- **Edit:** Change `θ ≡ t ∈ (φ + β, φ + β + ε)` to `θ ≡ t + π ∈ (φ + β, φ + β + ε)`.

### Fix 2 (Should fix — R1.5): Rigor hardening in `corner_slack_iv.py`
The interval certificate already passes all 207,310 boxes with worst certified margin `7.835e-07` above `1.02` (~17 orders of magnitude above the `arb` radius), so the mathematical conclusion is completely solid. Three small edits make the interval enclosures strictly airtight with zero float-rounding shortcuts:
1. **Exact `arb` enclosure in `ball(lo, hi)` (`corner_slack_iv.py`, line 53):**
   Currently `arb((lo + hi) / 2, (hi - lo) / 2 * (1 + 1e-12) + 1e-300)` computes the midpoint in 53-bit float; at depth 12 (`hi - lo ~ 1e-6`), the padding `(hi - lo) / 2 * 1e-12 ~ 5e-19` is smaller than float rounding of `(lo + hi) / 2` (`~2e-16`).
   Replace with exact `arb` construction:
   ```python
   def ball(lo, hi):
       a, b = arb(lo), arb(hi)
       return arb((a + b) / 2, (b - a) / 2)
   ```
   (Verify `bl.contains(a)` and `bl.contains(b)` hold.)
2. **Rigorous `arb` positivity check (`corner_slack_iv.py`, lines 135–136):**
   Currently `margin = float((val - 1 - ETA0).lower()); if margin >= 0:` tests the float midpoint of the lower-endpoint ball. Use the strict `arb` predicate `if val > 1 + ETA0:` for the certification decision (keeping `margin = float((val - 1 - ETA0).lower())` only for reporting `worst`).
3. **Inward clamping of `nu_b`, `nu_a` (`corner_slack_iv.py`, lines 73–74):**
   Clamping float `nu_b` to `[f(BARC[0]), f(BARC[1])]` can overshoot the true arc endpoint by `~1e-16` (geometrically harmless because the tangents lie outside the circles so $u(\phi - 10^{-16}) \in \operatorname{conv}\Gamma$, but clamping inward to `[f(BARC[0]) + PAD, f(BARC[1]) - PAD]` and `[f(AARC[0]) + PAD, f(AARC[1]) - PAD]` makes `u(nu_b), A + u(nu_a) ∈ Γ` immediate without that extra geometric fact).
4. **Refresh log:** Re-run `corner_slack_iv.py` and overwrite `results/logs/corner_slack_iv.log` so it records `7.835e-07` (and the hardened code) rather than the stale `0.0000` from the earlier `:.4f` format.

### Fix 3 (Minor clarity nits)
1. **`proof_thin_triangles.md` §10, line 466 (Step 1):** Mention explicitly that $q = \sin\alpha/\sin(\alpha+\beta) < 1$ because $\alpha < \alpha + \beta \le 4\phi \approx 66.5^\circ < 90^\circ$ (explaining `1 - q > 0`).
2. **`corner_slack_cert.py` lines 45–47 (optional, superseded by `corner_slack_iv.py`):** When `2*psi - DA <= a + b < 2*psi`, `a_ + b_` dips slightly below `2*psi`, so `sin(a_ + b_)` can dip slightly below `sin(2*psi)` in `Pmax`. Negligible against the `0.0088` margin and superseded by `corner_slack_iv.py`.

---

## 2. Summary Verdict Table (Keyed to `REVIEW_GUIDE_2.md`)

| Item | Verdict | Notes |
|---|---|---|
| **R1.1** Prop. C Step 1 | **✔** | $X\cdot d_1 = 1-\kappa_1$, $X\cdot d_2 = 1-\kappa_2$, explicit $\lambda_1, \lambda_2 > 0$ (using $2\psi+\beta \le 88.35^\circ < 90^\circ$ and $\alpha+\beta \le 4\phi < 90^\circ \implies q < 1$), and $|X|>1 \iff \alpha+\beta>2\psi$ all verified. |
| **R1.2** Lemma C1 (length) | **✔** | $|x+y| \le |x| + \hat x\cdot y + |y|^2/(2|x|)$ is exact for all $x\ne 0, y$; identity $\lambda_1+\lambda_2-\mu(w-\eta)=|X|^2$ gives $-\frac34|X|(|X|-1) < 0$. |
| **R1.3** Lemma C2 ($h$ decrease & $4.5^\circ$ margin) | **✔** | **(a)** Airtight: only $(T_2,C]\cup[C,T_2')$ is removed, so $h_d < h$ requires $C$ to be the unique support point, i.e. $\theta\in\operatorname{int}\operatorname{cone}(C)$. **(b)** Signs verified on both edges; $\sin^2(2\psi-2\phi)=0.13880$, $\arcsin(\sin^2(2\psi-2\phi)\cos 2\psi)=4.5538^\circ > 4.5^\circ$. |
| **R1.4** Lemma C3 (near $t=-90^\circ$) | **✔** | Uses only $A,B,C_1,C_2 \in \Gamma_d$; $\Psi_0(\tau) = \sec\psi\cos(|\tau|-\psi)$ (using $\sec\phi = 2\tan\psi$); $E(0)=\eta$; Lipschitz bound $K_1$; concavity on $[0,\psi]$ all verified. |
| **R1.5** Lemma C4 (`corner_slack_cert.py` / `corner_slack_iv.py`) | **✔** (harden `iv`) | `h()`, Lipschitz bounds ($p,q<1$ on $R$), enlarged $Z_0$ tests, and `h_low()` whole-arc conditions all verified. Re-ran `corner_slack_iv.py`: 207,310 boxes pass in ~1 s, worst margin `7.835e-07` above `1.02`. Apply the 3 small hardening edits in Fix 2. |
| **R1.6** Prop. C Conclusion | **✔** | Three-case split is exhaustive; all three upper bounds on $d > 0$ are strictly positive and independent of $t$. |
| **R1.7** Prop. C Remark | **✔** | Appropriately scoped ("no such corner deformation shortens the curve to first order"); does not overclaim. |
| **R2.1** Prop. S Gain lemma | **✔** | $B$'s normal cone is $[180^\circ-\phi, 270^\circ]$; for $\theta=180^\circ-\phi-\delta$, $(T_1'-B)\cdot u_\theta = +\tan\phi\sin\delta$. |
| **R2.2** Prop. S Case 1 | **✔** | $t+\pi \in [180^\circ+\phi, 180^\circ+\phi+\varepsilon]\subset[180^\circ-\phi,270^\circ]$, $h(t)+h(t+\pi)=1$, slack $q\tan\phi\sin(\beta-2\phi-\varepsilon)>0$ verified. |
| **R2.3** Prop. S Cases 2 & 3 | **✔** (1 typo) | Fact (W) and both point-pair bounds $(A,B)$, $(C,B)$ verified ($3\phi = 49.86^\circ > 90^\circ-2\psi = 34.89^\circ$). Fix typo `θ ≡ t` → `θ ≡ t + π` on line 422 (Fix 1). |
| **R2.4** Prop. S Construction | **✔** | Unique outward normals on open arc $(\phi,\phi+\varepsilon) \implies h_\varepsilon = h$ outside $I$ and $0 \le h - h_\varepsilon \le 1-\cos(\varepsilon/2)$ on $I$; all four $\varepsilon$ upper bounds strictly positive. |
| **R2.5** Prop. S Scope | **✔** | Together with symmetry and Prop. C, covers every boundary point (edges and corners) of Theorem A's region; base stays strictly the longest side ($\alpha+2\beta < 180^\circ$). |
| **R3.1** Lemma A.6′ Frontier argument | **✔** | Completely airtight. Start $f<0$ ($\theta_0+2\pi-\theta_m<\pi$), singleton $f>0$ ($\theta_c-\theta_{c-1}<\pi$), first crossing gives $\theta_{\text{opp}}\in[\theta_{c-1},\theta_c]$ with $t(F)<t(c)<t(T)$, automatically making the edge a gap. |
| **R3.2** Interface with Lemma A.7 | **✔** | Antipode of $e_g$'s outward normal in $M$'s normal cone is exact equivalence to $M$ lying on the parallel opposite support line. |
| **R3.3** `Lambda.lean` | **✔** | Live `#print axioms LIF.lambda_configuration` confirms `[propext, Classical.choice, Quot.sound]` only; `nxt`, `LambdaConf`, and hypotheses faithfully model the geometry without assuming the first step goes to vertex `1`. |
| **R4** T–D Lemmas A.4–A.7 audit | **✔** | A.5 WLOG transport under isometry (including reflection, $\sigma R_\theta \sigma^{-1}=R_{-\theta}\in SO(2)$) and time reversal preserves the admissible class; A.4 second gap $L_1 L_2$ and non-terminality of a gap endpoint for non-convex paths follow directly from `suffix_ivl`; A.5 steps (L) and (i)–(iii) check out cleanly. |
| **R5** Round-1 fixes | **✔** | All four fixes from `REVIEW_NOTES.md` verified in `proof_thin_triangles.md`, `cert_kspace.py`, and `REVIEW_GUIDE.md`. |
