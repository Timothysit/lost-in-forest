# Reviewer's guide, round 4: Theorem P (past the corner boundary)

Shared copy: https://claude.ai/artifact/VKZykh3a55sHhjiDtAafBh (same text). 2026-12-14.

## What is claimed and what to read

Round 4 covers one new claim, **Theorem P**: for triangles just past the corner boundary of Theorem A, the shortest
escape path has an exact length below ζ, attained by a new curve. Rounds 1–3 reviewed Theorem A (thin triangles) and
Theorem T (trapezoids); that material is out of scope except where Theorem P reuses it.

**Statement.** Let T = T(α, β) have minimum width w = 1 (the height to its longest side), with end angles α, β and
s = α + β. Define t₁(s) by 2 sin t₁ = cos s. If

- 2ψ ≤ s (ψ = 27.555°, Zalgaller's constant), and
- max(α, β) ≤ 2t₁(s),

then E(T) = L(s) = π − 2s − 2t₁ + 2 sin s, and the **tilted truncated caliper** Γ is a shortest escape path. The
region forces s ≤ 59.249°. At s = 2ψ it meets Theorem A exactly (t₁ = φ, L = ζ).

**The curve Γ.** Zalgaller's curve with φ replaced by t₁ at the ends and the corner cut by a segment in direction
u(180° + α − β), on the line u(90° + d)·x = k with d = α − β and 1 + k = cos α (2 cos β + a sin β), a = sec t₁.

**Proof outline** (§15 of `proof_thin_triangles.md`; the numerical exploration is in §14):

1. **Upper bound (15.1–15.2).** Closed form for Γ and its length L(s) (hand proof). The cut has length c ≥ 0 exactly
   when s ≥ 2ψ (hand lemma). Γ escapes T: six exact end identities plus an interval-arithmetic certificate over 218
   parameter boxes.
2. **Convex paths (15.3).** Theorem A's ledger with the measure ν_s (unit density on [t₁, 90° − s] and its mirror,
   atom 2 sin s at the gap normal). Block separation is exactly max(α, β) ≤ 2t₁. A new exact identity puts the corner
   state on the unit circle for every split of s.
3. **Non-convex paths (15.4).** Theorem A's rigidity argument, with the migration lemma's mass bound rechecked
   (0.686 < 1) and the five-point exclusion recertified on the new region.

**Files:** `proof_thin_triangles.md` §14–§15; `scripts/proof/phase2_geometry.py`, `phase2_escape_cert.py`,
`phase2_fivepoint.py`; `scripts/exploration/truncated_ledger.py`, `truncated_scalene.py`; logs in `results/logs/`;
Lean in `lean/LeanCert/MainP.lean`, `AnglesP.lean`, `IdentitiesP.lean`.

**Reporting:** please write findings to `REVIEW_NOTES_4.md` in the repo root, one entry per item below, each marked
✔ (checked), ✘ (error) or ? (unclear), with section and line references where possible.

## What to check, most worrying first

**R1. The escape certificate's use of exact zeros (15.2).** This is the step I am least sure is airtight.
F(θ) − 1 has exact zeros at the ends of three θ-intervals, and the certificate never evaluates F there. Instead it
relies on six end identities (a vertex triple sums to exactly 1 at each end) and factors them out:
F_struct(θ) − 1 = 2 sin((θ − x)/2)·Q·u at the mid-angle + 90°. Please check:

- each of the six identities and its one-line proof (the atom equation at ∓90°; a cos t₁ = 1 at t₁ and 180° − t₁;
  C₁ ∈ ℓ₁ and C₂ ∈ ℓ₂ with balance at 90° ∓ s);
- that using vertex lower bounds h(t) ≥ X·u_t is valid for every θ, including outside each vertex's normal cone;
- that the two arc windows give F ≥ 1 identically, including beyond the region boundary (the boxes overlap it
  slightly);
- that the code applies the factored test only on the side where the sign of sin((θ − x)/2) is known.

**R2. The corner state and block separation (15.3).** Check X = (−cos s, sin s) − 2 sin α·u(90° − β) =
u(180° + α − β) and the second corner state (−cos s, −sin s). Check that the walk's blocks are listed correctly, in
particular the B-window [180° + t₁ − β, 270° − α − 2β] ∪ [180° + t₁ + α, 270° − β], and that block separation is
exactly max(α, β) ≤ 2t₁.

**R3. The window argument with φ → t₁ (15.3).** The B-window spans 90° − t₁ < 90°, g ≥ 0 for θ ≥ 180°, and on
[180° + t₁ − β, 180°] g is one sinusoid with g = sin(2t₁ − β) ≥ 0 at its left end. Please check that the start state
of the B-window is the unit tangent (−sin t₁, −cos t₁), and that "2 sin t₁ = cos s" plays the role (I2) played in
Theorem A.

**R4. The length identity and c ≥ 0 (15.1).** len Γ = L(s) for every split of s, via r₁ + c + r₂ = 2 sin s − a cos s
and a cos s = 2 tan t₁. And c ≥ 0 ⟺ tan(s/2) ≥ 1/(2 cos t₁), with equality at s = 2ψ. Both are also in Lean
(`chain_length`, `length_identity`, `c_nonneg_criterion`); the question here is whether the Lean statements say what
the paper needs (for example that C₂ − C₁ is a non-negative multiple of −u(d), so the projection is the segment's
length).

**R5. The migration lemma's bound (15.4).** (1 + p + q)(π/2 − t₁ − s) ≤ 0.686 < 1, using p + q ≤ sec(s/2). Check
that the early and late states really are bounded by a sector's scalar mass under the new measure.

**R6. The non-convex step (15.4).** The Λ-gap bound h < L(s)/(1 + √2) ≤ 0.944 < 1 and the placements of §6 carry
over. The five-point exclusion was recertified on {α, β ≤ 2φ, 2ψ ≤ α + β ≤ 59.25°}, and in Lean on the wider
k-region cot(α + β) ≥ 0.55. Check that this region contains Theorem P's, and that "chain > ζ" (stronger than needed)
is what the certificate states.

**R7. Imported lemmas.** T–D Lemmas A.4, A.5, A.7, our Lemma A.6′ and the polygonal reduction are used with constant
L(s) instead of ζ. Please spot-check that each uses only "length < C" and h < w.

**R8. Upper-bound geometry.** That Γ is the convex chain described (r₁, r₂ > 0 certified, c ≥ 0 by hand), with the
hull's normal cones in the stated order.

## What the computer and Lean check

Three finite certificates and one Lean development back the proof. Everything else is hand argument.

| Check | Arithmetic | Result | Runtime | Rerun (from the repo root) |
| --- | --- | --- | --- | --- |
| Γ escapes T (15.2) | arb balls, 100 bits | 218 of 218 boxes pass | under 1 s | `python scripts/proof/phase2_escape_cert.py 0.25 1.0` |
| Negative control for the above | same | F ≥ 1 + 10⁻⁴ fails on every box tested | seconds | same command with a third argument `0.0001` |
| Five-point exclusion, angle cells (15.4) | exact rationals | 57 cells, worst bound 2.418 > ζ | 6 s | `python scripts/proof/phase2_fivepoint.py 1.0` |
| Five-point exclusion, k-space for Lean | exact rationals | 518 boxes, worst bound 2.351 > 2.29 | about 1 min | `LIF_C2=55/100 LIF_OUT=results/kspace_certificate_P.json python scripts/proof/cert_kspace.py` |
| Lean build | Lean 4 + Mathlib | builds, no `sorry` | about 2 min for the new files | `cd lean && lake build` |

**Lean statements** (`lean/LeanCert/`):

- `AnglesP.five_point_exclusion_P_angles`: for Zalgaller's φ, ψ (defining properties only) and every triangle in the
  region, every exceptional chain with gap height ≤ L(s)/(1 + √2) is longer than L(s). The link from angles to the
  k-region (t₁ ≤ φ, cot(α + β) ≥ 0.55, L(s) ≤ 2.29) is proved in Lean. The finite check uses `native_decide`.
- `IdentitiesP`: the cut equation, C₁ and C₂ on the cut, the chain and total length, the two corner states, the apex
  offset and the c ≥ 0 criterion. Standard axioms only.
- Negative control: the same data with the region constant lowered to 0.45 is rejected.

**Not computer-checked:** the ledger and window argument (15.3), the migration bound (15.4) and the imported
geometric lemmas, as for Theorem A. The escape certificate is ball arithmetic, not Lean. Please check in particular
the six exact identities it relies on (R1).

**Numerical cross-checks** (not part of the proof): `scripts/exploration/truncated_scalene.py` gives ledger
max |R| = 1 to 10⁻⁹ inside the region and about 1.00001 just outside, and the curve's escape length equals L(s) to
2·10⁻⁸ (`results/logs/truncated_scalene.log`).

## Questions outside the proof

- **Sharpness.** Theorem P does not claim its region is maximal. Numerically the ledger fails just outside
  max(α, β) = 2t₁(s), but the curve still escapes there, so E may be smaller than L(s). Does the write-up anywhere
  suggest sharpness it has not proved?
- **The end of the region.** The region stops at the isosceles angle g* = 29.62°, where block separation fails. Gibbs
  (viXra 1607.0015) reports the truncated-caliper phase up to about 30.8°. Is it stated clearly that 29.62°–30.8° is
  open?
- **Novelty.** As far as we know, Theorem P is the first exact value of E for triangles where the answer is not
  Zalgaller's curve (apart from the equilateral triangle and the Besicovitch/golden-gnomon cases). Please flag any
  prior result on scalene triangles or on the truncated caliper that we may have missed; `NOVELTY.md` lists what was
  searched.
- **Wording.** §14 still records the exploration that led to the theorem. Does it read clearly as background rather
  than as part of the proof?
