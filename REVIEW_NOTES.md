# Independent Review Notes: Theorem A (Thin Triangles)

Review of `proof_thin_triangles.md` (plus `thin_triangle_notes.md`, `literature_notes.md`, Python scripts, and `lean/LeanCert/`), keyed to `REVIEW_GUIDE.md`.

**Overall verdict:** The proof architecture and mathematics of Theorem A are sound, and the Lean 4 formalization (`five_point_exclusion_kernel`, `Identities.lean`, `Order.lean`) compiles with standard axioms only and faithfully models the paper's statements. Below are the item-by-item verdicts followed by a concrete, prioritized list of edits to apply.

---

## 1. Actionable Edits (Prioritized)

### Fix 1 (Must fix — A1.4 / A4): Interface gap between T–D Lemma A.9 (§6) and Lemma 5.1 (§5)
- **What is wrong:** As currently stated, Lemma 5.1 (`proof_thin_triangles.md` §5, lines 107–112) assumes the migrated walk has the exact form
  $$W_{P,S} = (P,\; \tfrac12 Z_0,\; \mathcal{A}\setminus P,\; Z_q,\; Z_p,\; \mathcal{B}\setminus S,\; \tfrac12 Z_0,\; S),$$
  with $P$ a fan prefix of $\mathcal{A}$ and $S$ a fan suffix of $\mathcal{B}$, and §6 (lines 178–180) claims T–D Lemma A.9 produces exactly this walk. Two things differ in the actual temporal order produced by Lemma A.9:
  1. **Order inside the migrated sets:** The early vertices $\{1,\dots,p^*\}$ (with $t(x) < t(F)$) are visited in **deque order** (decreasing on $[1,L]$, increasing on $[L,p^*]$, interleaved), **not** in fan order. Symmetrically, the late vertices $\{s^*,\dots,m-1\}$ (with $t(x) > t(T)$) are visited in deque order, not fan order.
  2. **Interior normal-cone vectors at $F$ and $T$:** Vertex $F=0$ carries both $\frac12 Z_0$ and its own interior normal-cone vectors $P_0 = V_F^{\text{int}}$ (which sit at the very front of $\mathcal{A}$). So $P_0$ is removed *together with $\frac12 Z_0$ at vertex $F$*, not before $\frac12 Z_0$. Symmetrically, vertex $T=m$ removes both $\frac12 Z_0$ and $S_0 = V_T^{\text{int}}$ (the very end of $\mathcal{B}$).
- **How to fix (the proof mechanism already works with zero extra work):**
  - Restate **Lemma 5.1** as: let $P = P_0 \sqcup P_1$ be any fan prefix of $\mathcal{A}$ (with $P_0$ a fan prefix of $P$ and $P_1 = P\setminus P_0$) and $S = S_1 \sqcup S_0$ any fan suffix of $\mathcal{B}$ (with $S_0$ a fan suffix of $S$ and $S_1 = S\setminus S_0$). Consider any walk of the form
    $$(\text{any ordering of } P_1,\; \tfrac12 Z_0 + P_0,\; \mathcal{A}\setminus P,\; Z_q,\; Z_p,\; \mathcal{B}\setminus S,\; \tfrac12 Z_0 + S_0,\; \text{any ordering of } S_1),$$
    where $\frac12 Z_0 + P_0$ is removed in one step (at $F$) and $\frac12 Z_0 + S_0$ in one step (at $T$). Then every state has $|R| \le 1$.
  - **Proof adjustments (minimal):**
    - *Group 1 (early states, while $P_1$ is removed, before $F$):* Every state is $-\sum_{v\in X} v$ for a subset $X \subseteq P_1 \subseteq \mathcal{A}$ (regardless of order), so by the triangle inequality $|R| \le \operatorname{mass}(\mathcal{A}) \le (1+\sec\psi)W \approx 0.6786 < 1$.
    - *Group 2 (middle states, from right after $F$ through $\mathcal{B}\setminus S$, before $T$):* Right after $F$, both $P_1$ and $\frac12 Z_0 + P_0$ have been removed, so the removed set is $\frac12 Z_0 \cup P$ — an exact fan prefix of $W(\alpha,\beta)$! The remaining vertices between $F$ and $T$ are visited in fan order (`Order.lean`: `remaining_ordered`), and $S_0 \cup S_1 = S$ plus the second $\frac12 Z_0$ remain pending throughout Group 2. Hence every middle state coincides with a state of $W(\alpha,\beta)$, so $|R| \le 1$ by §4.
    - *Group 3 (late states, from right after $T$ onward):* Every state is $+\sum_{v\in Y} v$ for a pending subset $Y \subseteq S_1 \subseteq \mathcal{B}$ (regardless of order), so $|R| \le \operatorname{mass}(\mathcal{B}) \le 0.6786 < 1$ directly by the triangle inequality (or via $\sigma\circ\mathrm{rev}$ to Group 1, keeping $\sigma\circ\mathrm{rev}$ explicitly for the A-window in §4).
  - Update §6 (lines 178–180) and §7 row "Lemma A.10" (line 210) to match this phrasing (identifying $P_0 = V_F^{\text{int}}$, $P_1 = V(\{1,\dots,p^*\})$, $S_1 = V(\{s^*,\dots,m-1\})$, $S_0 = V_T^{\text{int}}$).
  - *(Optional polish for §6 / §7 line 208):* Apply $\sigma$ (when the complementary chain $F\to M\to T$ is CW, i.e. $x_F < x_T$) **before** constructing the two triangle placements rather than after. That way both placements happen directly in the CCW frame ($x_T < x_F$, $t(F)<t(M)<t(T)$) with no need to track anchors across $\sigma$: Placement 1 (left-arm support) uses time reversal ($F\leftrightarrow T$) to match the $x_F \le x_T$ convention of the five-point certificate, while Placement 2 reflected by $\sigma$ already has $x_{\sigma(F)} < x_{\sigma(T)}$.

### Fix 2 (Must fix — A8.1): Normalisation typo in §7 table row "Lemma 3.2"
- **Location:** `proof_thin_triangles.md` §7, line 198 (and `REVIEW_GUIDE.md` A8.1, line 109).
- **What is wrong:** Line 198 says:
  > Holds with weights (sin(α+β), sin β, sin α) and offset sin α sin β.
  Under the paper's normalisation $w = 1$ (line 16), the criterion in §2 (line 47) is $h(t) + p\,h(t+\pi+\alpha) + q\,h(t+\pi-\beta) \ge 1$ with $p=\sin\beta/\sin(\alpha+\beta)$, $q=\sin\alpha/\sin(\alpha+\beta)$. Clearing $\sin(\alpha+\beta)$ gives **offset $\sin(\alpha+\beta)$**, not $\sin\alpha\sin\beta$. (The offset $\sin\alpha\sin\beta$ is for unit base $c_T = 1$, as in `escape.py` and `literature_notes.md`.)
- **How to fix:** Change `offset sin α sin β` to `offset sin(α+β)` (under $w=1$; or write `offset w·sin(α+β) = c_T·sin α sin β`).
- *(Optional one-line clarification in §2):* Explicitly note that "escape" is under proper rigid motions ($SE(2)$); because Zalgaller's curve is reflection-symmetric, the theorem immediately holds under full isometries ($E(2)$) as well.

### Fix 3 (Should fix — C1): Soften or rigorously back the sharpness claim
- **Location:** `proof_thin_triangles.md`, lines 11–12.
- **What is wrong:** The sentence right after Theorem A — *"Both constraints are sharp: outside the region the scaled Zalgaller curve can be locally shortened (thin_triangle_notes.md; corner_test.py, onset_scan.py)."* — reads as a proved claim, whereas the evidence cited is numerical + first-order perturbation heuristics.
- **How to fix (pick one):**
  1. **Conservative (recommended unless proving both sides):** Soften to *"Numerical tests and first-order perturbation analysis indicate that both constraints are sharp: just outside either boundary, local deformations appear to shorten the scaled Zalgaller curve (thin_triangle_notes.md; corner_test.py, onset_scan.py)."*
  2. **Rigorous partial/full upgrade (optional):** The boundary $\max(\alpha,\beta)\le 2\phi$ actually admits a ~5-line rigorous proof: for $\beta > 2\phi$, at $t=\phi$ we have $t+\pi-\beta = (180^\circ-\phi)-(\beta-2\phi)$, so $P_1'$ beats $B$ by $\tan\phi\sin(\beta-2\phi)>0$, giving strict positive slack $F_{\Gamma_Z}(t) \ge 1 + c > 1$ on $[\phi,\phi+\varepsilon]$ (and no other tight constraint samples $(\phi,\phi+\varepsilon)$ for $\alpha < 2\phi$ and $\beta$ near $2\phi$). Replacing that sub-arc by its straight chord strictly shortens $\Gamma_Z$ while keeping it an escape path. (The $\alpha+\beta \le 2\psi$ boundary would still need a careful neighbourhood check around $t=-90^\circ$ for a full analytic proof.)

### Fix 4 (Minor nits & numerical typos)
1. **`proof_thin_triangles.md` §5, line 119:** `sec(ψ) = 1.1278` → `sec(ψ) = 1.12795` (exact: `1.127949502...`; the product bound `(1 + sec ψ) W = 0.67858 < 0.679 < 1` is unaffected).
2. **`proof_thin_triangles.md` §4, line 68:** `f = ½ is forced on the candidate by (I2)` → clarify that $f = \frac12$ is forced by symmetry / matching $R_y(\phi)=\cos\phi$ using $\mu = 2\sin 2\psi$, while (I2) ($\cos 2\psi = 2\sin\phi$) forces $R_x(\phi)=-\sin\phi$ so $R(\phi)$ lands on the unit circle.
3. **`proof_thin_triangles.md` §4, line 96 ("Consequence"):** Add a brief sentence noting how ties at exposed edges are handled: continuous blocks have measure $0$ at any single edge normal, $Z_0$ is split equally between the two gap endpoints, and if $Z_q$ or $Z_p$ falls on an exposed edge $P_i P_{i+1}$ it can be assigned to either endpoint without leaving the angular walk.
4. **`cert_kspace.py`, line 7 (stale comment):** `cot(2 phi) = 1.52488...`, `cot(2 psi) = 0.69767...` → fix to `cot(2 phi) = 1.52602...`, `cot(2 psi) = 0.69733...` (matches `proof_thin_triangles.md` and `Main.lean`; rational bounds `1.52` and `0.69` are unaffected).
5. **`REVIEW_GUIDE.md` A2.3, line 51:** `270° − 2ψ − β ≥ 181.7°` → `≥ 181.65°` (exact minimum at $\beta=2\phi$ is `181.6525° > 180°`).

---

## 2. Summary Verdict Table (Keyed to `REVIEW_GUIDE.md`)

| Item | Verdict | Notes |
|---|---|---|
| **A1** Frame & orientation (non-convex) | ✔ (1–3), **✘ (4)** | Items 1–3 verified. Item 4 has the Lemma 5.1 / Lemma A.9 interface gap (deque order inside $P_1, S_1$ + $P_0, S_0$ bundled with $\frac12 Z_0$ at $F, T$); see Fix 1. |
| **A2** Window-block estimate (§4) | **✔** | All 6 sub-items verified from scratch. Tiny bound typo `181.7°` → `181.65°` in `REVIEW_GUIDE.md`. |
| **A3** Corner condition (§4) | **✔** | States $R(\phi)$, $d_1$, $X$, $d_2$, removal order ($Z_q$ before $Z_p$), and $\alpha+\beta-2\psi \in (-\pi,\pi)$ all verified. Minor wording nit on (I2) vs. $f=\frac12$ at line 68. |
| **A4** Lemma 5.1 (migrations) | **✔** (needs Fix 1) | Algebra of Groups 1–3 (including $\sigma\circ\mathrm{rev}$) verified sign-for-sign. Fix `sec(ψ) = 1.1278` → `1.12795` and generalize statement per Fix 1. |
| **A5** Convex case (§4) | **✔** | Start normal cone, exposed-edge ties, and CW→CCW via $\sigma$ all check out. Add one line on exposed-edge ties. |
| **A6** Placement & five-point exclusion (§6) | **✔** | Inequality system, clearance ($r(B)=c_T(1-y_B)>0$ + translation + IVT giving $D\ne B$), coincident labels, and the 14 exceptional orders ($20-6=14$, closed under reversal, exact match with `Data.lean`) all verified. |
| **A7** Imports from T–D (§7) | **✔** (with caveat) | Interfaces/hypotheses for Prop. A.1, Lemma A.2, Lemma A.5 admissibility (hull-monotonicity), and one-segment bound ($c_T \ge 2\cot\psi = 3.833 > \zeta$) verified from first principles. Note: internal proofs inside T–D's PDF (`2607.24483`) for Lemmas A.4–A.7 were not read verbatim in this review. |
| **A8** Calibration setup & identities | **✘ (A8.1 typo)**, ✔ (rest) | Fix `offset sin α sin β` → `offset sin(α+β)` under $w=1$ in §7 line 198 (Fix 2). Orientation, total mass $\zeta$, and depressed cubic $\sin 3\theta = 17/64$ all verified. |
| **B** Lean formalization | **✔** | Live `#print axioms` confirmed `five_point_exclusion_kernel`, `Identities`, and `Order` use only `[propext, Classical.choice, Quot.sound]`. `Basic.lean`, `Order.lean`, and all 4 numeric links ($\cot 2\phi, \cot 2\psi, \zeta, 2.29/(1+\sqrt2)$) faithfully match the paper. Fix stale comment in `cert_kspace.py` line 7. |
| **C1** Sharpness | **Soften / prove** | Lines 11–12 slightly overclaim without a proof; see Fix 3. |
| **C2** Novelty | **✔** | Web/arXiv check of Deng (`2608.01393`, `2606.13987`, `2607.18563`), Temerev–Doria (`2607.24483`), Keller (`2609.21968`), Wichiramala–Panraksa (`2606.14625`), Canel (`2609.31352`), and Oct–Dec 2026 preprints found no proved exact result covering thin scalene or general thin isosceles triangles. `literature_notes.md` appears current. |
