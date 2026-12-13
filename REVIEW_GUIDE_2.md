# Reviewer's guide, round 2: new material since the first review

Thank you for the first review (REVIEW_NOTES.md). Every fix you suggested has been applied. Since then, three
results and one audit have been added. **None of the new material has been independently read yet.** Section
numbers (§) refer to `proof_thin_triangles.md`; "T–D" is Temerev–Doria, arXiv 2607.24483.

**What is new.**
- **Proposition C** (§10): the corner constraint α + β ≤ 2ψ is sharp. Computer-assisted in one step.
- **Proposition S** (§9): the arc constraint max(α, β) ≤ 2φ is sharp. Fully analytic.
- **Lemma A.6′** (§7): a self-contained proof of the Λ-configuration theorem for standard paths. It is
  formalised in Lean as `lambda_configuration`, so the proof no longer cites Coulton–Movshovich.
- **A line-by-line check** of T–D Lemmas A.4–A.7 (§7), which you flagged as not re-read.

**What I'd like from you.** A verdict per item below (✔ / ✘ / unsure, plus a note), keyed to the item numbers. The
items are ranked by how much I worry about them. Theorem A itself does not depend on R1–R2; they only show that its
region cannot be enlarged.

---

## R1. Proposition C, corner sharpness (§10): highest priority

The idea: the calibration's corner state X = d₁ − qμ·u_{90°−β} (§4) is used as a first-order descent direction.
Write X = λ₁d₁ + λ₂d₂ and move the corner C to the two points C + d·v₁ and C + d·v₂, where
v₁ = −λ₁d₁ + w·e_y and v₂ = λ₂d₂ + w·e_y.

1. **Step 1.** Check:
   - X·d₁ = 1 − κ₁ and X·d₂ = 1 − κ₂, using d₁ − d₂ = μ(p·u_A + q·u_B);
   - the explicit λ₁ and λ₂, and that both are positive. λ₁ > 0 uses 2ψ + β ≤ 88.3° < 90°;
   - that |X| > 1 ⇔ α + β > 2ψ is exactly the corner identity of §4.
2. **Lemma C1 (length).** Check:
   - the inequality |x + y| ≤ |x| + x̂·y + |y|²/(2|x|), applied to the two outer segments of length tan ψ;
   - the first-order identity λ₁ + λ₂ − μ(w − η) = λ₁X·d₁ + λ₂X·d₂ = |X|². With it, the coefficient is
     |X| − |X|² + μη = −¾|X|(|X| − 1).
3. **Lemma C2 (where h can decrease).** This is the step I am least sure of.
   - (a) Is h_d ≥ h really true outside int cone(C)? The deformation removes the open segments T₂C and CT₂′. Their
     support directions, 90° ∓ 2ψ, are also supported by T₂ and T₂′, which remain. Please confirm that no other
     direction loses its support point.
   - (b) The 4.5° loss-free margin. Check:
     - the bound w/λ₁ ≥ q·sin(2ψ − β) ≥ sin²(2ψ − 2φ) = 0.1388, which needs λ₂, p, η ≥ 0;
     - the step "sin x ≤ (w/λ₁)·cos 2ψ suffices", which uses cos(2ψ − x) ≥ cos 2ψ for 0 ≤ x ≤ 2ψ;
     - the mirror argument with v₂ at the other edge of the cone.
4. **Lemma C3 (near t = −90°).** Check:
   - the closed form Ψ₀(τ) = max(0, sec φ·sin τ) + C·u_{90°+τ} = sec ψ·cos(|τ| − ψ). This uses sec φ = 2 tan ψ;
   - that the bound only uses points of the deformed curve (A, B, C₁, C₂);
   - E(0) = η, and the Lipschitz bound |E(τ) − E(0)| ≤ (p|v₂| + q|v₁|)|τ|;
   - the concavity step: Ψ₀ ≥ 1 + (sec ψ − 1)|τ|/ψ on |τ| ≤ ψ.
5. **Lemma C4 (computer-certified slack, `corner_slack_cert.py`).**
   - It claims F ≥ 1.02 on every t with |t + 90°| ≥ ψ that has a direction in Z₀, uniformly over the parameter
     region.
   - Please check:
     - that `h()` is the exact support function of Zalgaller's curve;
     - the Lipschitz constants, in particular |∂p/∂α| ≤ 1/sin²(α+β) and sin(α+β) ≥ sin 2ψ on the region;
     - that enlarging the Z₀ membership test by the cell half-widths really covers every point in a cell.
   - The float version has margin 0.0288 against a target of 0.02. It is now also certified in interval arithmetic
     (`corner_slack_iv.py`, python-flint arb): all 207,310 boxes pass, and a negative control at target 1.15 fails.
     Please check `h_low()`: every point it uses must lie in conv Γ, and the whole-arc support must be used only
     when the angle ball lies inside the arc's normal range.
6. **Conclusion.** Is the three-case split exhaustive?
   - |t + 90°| ≤ ψ;
   - some direction of t lies in Z₀;
   - neither.

   Is the choice of d consistent with all three lemmas?
7. **The Remark** says that if |X| ≤ 1 there is no first-order improvement. This is only claimed for the corner
   deformation family, and is not used in the proof. Please check the wording does not overclaim.

## R2. Proposition S, arc sharpness (§9)

1. **Gain lemma.** For θ = 180° − φ − δ: T₁′·u_θ − B·u_θ = tan φ · sin δ. Check the sign convention, i.e. which side
   of 180° − φ B's normal cone lies on.
2. **Case 1** (t ∈ I). Check h(t) + h(t + π) = 1, and that B supports t + π, so B's normal cone [180° − φ, 270°]
   contains [180° + φ, 180° + φ + ε]. Check the slack q·tan φ·sin(β − 2φ − ε). This is the only case that uses
   β > 2φ.
3. **Cases 2 and 3.** Check the bound F ≥ width (sublinearity of h plus balance), and the point pairs used:
   - case 2 uses (A, B) and θ ∈ (−φ, φ);
   - case 3 uses (C, B) and θ ∈ (90° − 2ψ, 90°), which needs 3φ > 90° − 2ψ and φ + β + ε < 90°.
4. **Construction.** Check that h changes only on I, and by at most 1 − cos(ε/2). Check the ε constraints:
   ε < min(α, β − 2φ, 90° − φ − β, 90° − φ − 2ψ).
5. **Scope.** The hypotheses are 0 < α < 2φ < β < 90° − φ. Together with R1, does this give sharpness along the
   whole boundary of the region?

## R3. Lemma A.6′, the Λ-configuration theorem for standard paths (§7)

1. **The frontier argument.**
   - The unvisited set is an interval [l, r]; this is Order.lean `suffix_ivl`.
   - f = θ_{l−1} + π − θ_r increases at each step, is negative at the start and positive at the last vertex.
   - At the first sign change, the visited vertex supports the antipode of the stationary frontier edge, and that
     edge is a gap straddling it in time.
2. **The interface with Lemma A.7.** A.7 needs a gap FT and a hull vertex M on the parallel opposite support line,
   with F ≺ M ≺ T. Is "the antipode of e_g's normal lies in M's normal cone" the same statement?
3. **Lean** (`lean/LeanCert/Lambda.lean`, `lambda_configuration`). Does the formal statement model the geometry?
   - θ is a lift of the outward normals, with vertex k ≥ 1 having cone [θ_{k−1}, θ_k];
   - `nxt` gives the far endpoint of an edge (e_m joins m and 0);
   - `LambdaConf` is the conclusion.

   The Lean proof uses only the start and turn inequalities. It does not assume the first step goes to vertex 1.

## R4. Line-by-line check of T–D Lemmas A.4–A.7 (§7)

Spot-check the record, especially:
1. **A.5's WLOG step for a scalene triangle.** It transports the admissible class by an isometry or time reversal.
   The image class is the escape class of the image triangle, which keeps the closure property.
2. **A.4.** The existence of the second gap L₁L₂, derived from the deque order.
3. **A.5.** The exclusion of case (L), and steps (i)–(iii).

## R5. Round-1 fixes

Please confirm each item of REVIEW_NOTES.md is addressed:
- **Fix 1:** Lemma 5.1 (§5) now allows the migrated sets in any order, groups F's and T's own cone vectors with the
  half-atoms, and bounds the late states directly. §6 and the §7 rows were updated to match.
- **Fix 2:** the offset in the §7 table.
- **Fix 3:** the sharpness wording, which is now superseded by Propositions S and C.
- **Fix 4:** the numerical nits.

---

## Files

| File | What it is |
|---|---|
| `proof_thin_triangles.md` | the proof: §7 (A.4–A.7 audit, Lemma A.6′), §9 (Prop. S), §10 (Prop. C) |
| `corner_slack_cert.py` | Lemma C4 certificate (about 1.5 min) |
| `corner_sharp.py` | Prop. C end-to-end numerical check |
| `sharpness_arc.py` | Prop. S numerical check |
| `lambda_check.py` | randomised check of both Λ-constructions (20,000 cases) |
| `lean/LeanCert/Lambda.lean` | Lean proof of Lemma A.6′ (build: see `lean/README.md`) |

Notes keyed to R1–R5 are easiest to act on.
