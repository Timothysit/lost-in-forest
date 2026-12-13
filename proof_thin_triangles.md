# Thin triangles escape like strips: proof (2026-12-13; draft, pending independent check)

**Theorem A.** Let T be a triangle whose longest side has end angles α, β, and let w be its minimum width (the
altitude onto the longest side). If

  α + β ≤ 2ψ (= 55.1107°) and max(α, β) ≤ 2φ (= 33.2369°),

then E(T) = ζ·w, and Zalgaller's strip curve scaled by w is a shortest escape path. Here
φ = arcsin(1/6 + (4/3)·sin(arcsin(17/64)/3)), tan ψ = sec φ / 2, and ζ = 2.27829164…

Both constraints are sharp: outside the region the scaled Zalgaller curve can be locally shortened
(thin_triangle_notes.md; corner_test.py, onset_scan.py).

The architecture follows Temerev–Doria's proof for the golden gnomon (arXiv 2607.24483, abbreviated T–D):
balanced support calibration, convex/non-convex split, rigidity via a Λ-gap. The source measure, the ledger walk
and all the quantitative estimates are new. Normalise w = 1 throughout.

Status legend: **[A]** analytic proof written here; **[T–D]** carries over verbatim from T–D, since it does not use the
triangle's shape (audited in §7); **[C]** rigorous computer certificate (exact rational arithmetic plus interval
constants); **[N]** numerical cross-check only, not used in the proof.

---

## 0. Zalgaller's curve and two identities [A]
- Coordinates: B = 0, A = (sec φ, 0), C = (tan ψ, 1).
- The curve: A → tangent of length tan φ → unit arc about B over normals [φ, 90° − 2ψ] → tangent of length tan ψ
  → C, then the mirror image (x ↦ sec φ − x) back to B.
- It is a convex path: it follows its hull boundary, traversed CCW, and its single gap is BA, with normal −90°.
- Two identities, both exact (checked to 1e-16; they follow from the defining cubic for φ):

  (I1) sin 2ψ = tan φ + tan ψ,    (I2) cos 2ψ = 2 sin φ.

- (I1) gives the length ζ = π − 2φ − 4ψ + 2 sin 2ψ.
- **Proof of (I1) and (I2).** Write s = sin φ, c = cos φ, so tan ψ = 1/(2c). Then
  cos 2ψ = (4c² − 1)/(4c² + 1) and sin 2ψ = 4c/(4c² + 1).
  - (I2) ⟺ 4(1 − s²) − 1 = 2s(5 − 4s²) ⟺ 8s³ − 4s² − 10s + 3 = 0.
  - (I1) ⟺ 8c² = (2s + 1)(4c² + 1) ⟺ the same cubic.
  - The given formula for sin φ is the trigonometric solution of this cubic for its root in (0, 1/2): sin φ = 0.28600.
    The cubic's roots are −1.043, 0.286 and 1.257.

## 1. Upper bound [A]
T lies inside a strip of width w, so anything that escapes the strip escapes T. Hence E(T) ≤ ζw.

## 2. Escape criterion and calibration [A]
- **Escape criterion.** A compact set P escapes T iff, for every t,

  h(t) + p·h(t+π+α) + q·h(t+π−β) ≥ 1,  with p = sin β/sin(α+β), q = sin α/sin(α+β),

  where h is the support function of conv P. This is T–D Lemma 3.2 with general weights. Balance:
  u_t + p·u_{t+π+α} + q·u_{t+π−β} = 0.
- **Source measure** ν, the dual solution of the strip problem:
  - density 1 on [φ, 90° − 2ψ] ∪ [90° + 2ψ, 180° − φ];
  - an atom μ = 2 sin 2ψ at −90°.
  - Total mass: 2(90° − φ − 2ψ) + μ = ζ, by (I1).
- **Lower sandwich.** Integrating the criterion against any rotation of ν gives Σ_j h(v_j) ≥ ζ.
- **Upper sandwich (T–D Lemmas 4.1–4.2, general).** Aggregate the vectors over normal cones and apply Abel
  summation: Σ_j h(v_j) = Σ_i R_{i+1}·(P_{i+1} − P_i) ≤ len, provided every suffix state satisfies |R_i| ≤ 1.
- **Tightness.** On the candidate the criterion is tight on supp ν, and R is the unit tangent. Numerically,
  S = len = ζ to 1e-15 and |R| = 1 + 1e-8 (calibration.py).

## 3. Reduction to standard paths [T–D Prop. A.1]
- A shorter rectifiable escape path would give a standard polygonal escape path η with len η < ζ: simple, with its
  vertices exactly the hull vertices, each visited once, and shortest among escape paths with at most N segments.
- **One segment.** A segment of length ℓ escapes iff ℓ ≥ the longest side, which is cot α + cot β ≥ 2 cot ψ = 3.83 > ζ.

## 4. The angular ledger (the ledger lemma) [A]
- Rotate ν so that its atom points along the outward normal of a gap. Split the atom equally between the gap's
  two endpoints; f = ½ is forced on the candidate by (I2).
- Listing the vectors in CCW angular order from the gap normal gives the walk

  ½Z₀ | A-window (p- and q-pieces of the A-arc sources) | B-arc | Z_q (q·μ at 90°−β) | Z_p (p·μ at 90°+α) |
  A-arc | B-window | ½Z₀.

- **Block separation ⇔ max(α, β) ≤ 2φ.** The A-window ends at −φ+α while the B-arc starts at φ. The A-arc ends
  at 180°−φ while the B-window starts at 180°+φ−β. The corner atoms lie between the arc blocks iff α, β ≤ 2ψ.
- **Arc blocks.** Only unit-density role-0 vectors are present, so R moves along the unit circle (dR/dθ = −u_θ,
  R ⊥ u_θ). The states at the block ends are Zalgaller's tangents.
- **Corner.** Before the corner, R = d₁ = (−cos 2ψ, sin 2ψ). The intermediate state X = d₁ − qμ·u_{90°−β}
  satisfies

  1 − |X|² = qμ·(2 sin(2ψ−β) − qμ),  and  sin(α+β)·sin(2ψ−β) − sin α·sin 2ψ = −sin(α+β−2ψ)·sin β.

  So **|X| ≤ 1 ⇔ α + β ≤ 2ψ**. After the corner, R = d₂ = (−cos 2ψ, −sin 2ψ), which is a unit vector.
- **Window blocks.**
  - In the B-window, R(θ) = K + c·u_θ^⊥ on each piece, so g(θ) := R(θ)·u_θ is a sinusoid on each piece.
  - The block spans 18.27° + α + β < 90°. Written out,
    g(θ) = −sin 2ψ·sin θ + Σ(positive integrals of cos(σ − θ), with σ − θ ∈ [0°, 90°)).
    So g ≥ 0 for θ ≥ 180°.
  - On the remaining stretch [180°+φ−β, 180°], g is a single sinusoid, with g = sin(2φ − β) ≥ 0 at the left end
    and g > 0 at 180°. Hence g ≥ 0 there too.
  - Since d|R|²/dθ = −2c(θ)·g(θ) ≤ 0, |R| is non-increasing across the block. It starts at the unit tangent
    (−sin φ, −cos φ) and ends at (0, −sin 2ψ).
  - The A-window follows by time reversal plus reflection, which maps the walk of T(α, β) to that of T(β, α).
    The region is symmetric.
- **Consequence (convex case).** For a convex standard path traversed CCW, the hull vertices are visited in fan
  order, so its ledger states are a subset of this walk's states. A CW path is the reflection of a CCW path for
  T(β, α). **Every convex escape path therefore has len ≥ ζ.**
- [N] cross-check: angular_ledger() on a 1° grid of 2176 triangles gives max|R| ≤ 1 exactly on the region, with
  0 mismatches.

## 5. Ledger with migrations (analogue of T–D Lemma 4.4) [A]
Notation:
- W(α, β) = (½Z₀, 𝒜, Z_q, Z_p, ℬ, ½Z₀) is the walk of §4. Here 𝒜 = (A-window, B-arc) is the sector before the
  corner atoms and ℬ = (A-arc, B-window) the sector after. The atom is split evenly, so both halves equal ½μ·u_{−90°}.
- Since the vectors sum to 0, the state after removing a set X of vectors is R = −Σ_{v∈X} v.

**Lemma 5.1.** Let T = T(α, β) lie in the region. Let P be any prefix of 𝒜 and S any suffix of ℬ, in fan order;
blocks may be subdivided arbitrarily. Then every state of the migrated walk

  W_{P,S} = (P, ½Z₀, 𝒜∖P, Z_q, Z_p, ℬ∖S, ½Z₀, S)

has |R| ≤ 1.

*Proof.* Split the states of W_{P,S} into three consecutive groups.

1. **Early states: while P is removed, before the first ½Z₀.**
   - Such a state is −(a partial sum of P), so its norm is at most the scalar mass of 𝒜.
   - That mass is (p + q + 1)·W, where W = π/2 − φ − 2ψ = 0.31889.
   - p + q = (sin α + sin β)/sin(α + β) = cos((α−β)/2)/cos((α+β)/2) ≤ sec(ψ) = 1.1278, because α + β ≤ 2ψ.
   - So the mass is ≤ 2.1278 · 0.31889 = 0.6786 < 1.
2. **Middle states: from the first ½Z₀ until ℬ∖S is exhausted.**
   - Since P is a prefix of 𝒜, the removed set is ½Z₀ together with an initial fan segment of
     (𝒜, Z_q, Z_p, ℬ∖S).
   - This is exactly the removed set of the unmigrated walk W at the corresponding moment. S is still pending in
     both walks, because S is a suffix of ℬ.
   - So these are states of W, and |R| ≤ 1 by §4. This includes the state right after the first ½Z₀, which equals
     W's state after ½Z₀ and P.
3. **Late states: from the last ½Z₀ on, with S pending.** Use time reversal plus reflection.
   - Reversing a walk replaces the state after k removals by minus the state after n − k removals, so norms are
     unchanged.
   - Let σ be the reflection (x, y) ↦ (−x, y). It fixes the gap normal −90° and the atom, and maps u_θ to u_{180°−θ}.
     It therefore reverses CCW angular order, and it preserves norms.
   - σ maps ν to itself: the B-arc normals [φ, 90°−2ψ] go to the A-arc normals [90°+2ψ, 180°−φ], and the atom −90°
     goes to itself.
   - For a source t, put t′ = 180° − t. Then σ sends the triple
     (u_t, p·u_{t+π+α}, q·u_{t+π−β}) to (u_{t′}, p·u_{t′+π−α}, q·u_{t′+π+β}).
     This is exactly the triple of T(β, α) at t′: its weights are p′ = sin α/sin(α+β) = q on u_{t′+π+β}, and
     q′ = sin β/sin(α+β) = p on u_{t′+π−α}.
   - Hence **σ(reverse W(α, β)) = W(β, α)**, block by block, with σ(reverse ℬ) = 𝒜′ and σ(reverse 𝒜) = ℬ′.
     This was checked numerically to 1e-12 for several (α, β).
   - Under this map the suffix S of ℬ becomes a prefix P′ of 𝒜′, and the late states of W_{P,S}(α, β) become the
     early states of W_{P′,∅}(β, α).
   - Those are bounded by group 1 applied to T(β, α), which lies in the region since the region is symmetric.
     The bound depends on p + q, which is symmetric too. □

Remarks:
- The same symmetry gives the A-window bound of §4 from the B-window bound for T(β, α).
- [N] cross-check: migrated_ledger_max() over 468 triangles. Migration never increases max|R| (difference ≤ 1e-15).

## 6. Non-convex paths: rigidity (analogue of T–D Prop. 5.1)
- **Λ-gap [T–D Lemma A.7 + Lemma A.5 + Theorem A.6].** A non-convex standard minimiser has a gap FT, an
  opposite hull vertex M with F ≺ M ≺ T, and len ≥ (1+√2)h. Since len < ζ, h < h_max = ζ/(1+√2) = 0.9437 < 1 = w.
- **Placements (as T–D §A.3).**
  - Put T's longest side on the gap line, with the path on the triangle's side. Since h < 1, the apex is clear.
  - Slide until the arm at the α end supports the path (contact B); the other arm must then be crossed (point D).
  - Repeat with the roles of the arms exchanged, which is the same as the configuration for T(β, α).
- **[C] Outer-order exclusion — CERTIFIED (certify_fivepoint.py, results/fivepoint_certificate.json).**
  - There are 14 temporal orders of F, B, M, D, T with F ≺ M ≺ T in which B or D lies outside (F, T).
  - Setting: x_F ≥ 0, x_T ≥ x_F, x_M ≥ h·cot α, 0 ≤ y_B, y_D ≤ h ≤ h_max. The claim is that every 4-chord chain
    through the five points, in such an order, is longer than ζ.
  - **Certificate.** For rational vectors |q_i| ≤ 1 (checked exactly), chain ≥ Σ q_i·(P_{i+1} − P_i). This is
    affine in z = (x_F, x_T − x_F, y_B, y_D, x_M − h cot α, h), with coefficients affine in (cot α, cot β).
    - Its minimum over the z-domain is exact and closed-form: the recession coefficients must be ≥ 0, each y_* gives
      min(0, c)·h, and h gives min(0, ·)·h_max.
    - Over a box of (cot α, cot β) the minimum sits at the 4 corners.
    - The q_i are chosen per cell by maximising this concave bound, then rounded to rationals.
  - **Inputs.** Outward-rounded interval bounds (mpmath.iv, 120 bits, converted exactly to rationals) for cot,
    ζ, h_max, 2φ and 2ψ. All other arithmetic is exact (Fractions).
  - **Near-degenerate cells.** Where α or β < 1.25°: every chain passes through B and D, which are at least
    (cot α + cot β)(1 − h_max) apart horizontally, and this exceeds ζ.
  - **Result.** 279 cells (2° grid) cover S = {α, β ≤ 2φ, α + β ≤ 2ψ}. **Every cell is certified. The worst
    certified bound is 2.4534 > ζ = 2.2783**, on the cell [27.25°, 29.25°]², which slightly overshoots the corner
    of S. Runtime is 14 s.
  - **Coverage of all placements.** Right-arm support reduces to left-arm support for T(β, α) by reflection; S is
    symmetric. F to the right of T reduces to F to the left by time reversal, and the 14 orders are closed under
    reversal. So the single certified configuration covers every case.
  - Conclusion: in a counterexample both arm contacts lie in the open interval (F, T).
- **Anchored sweep [T–D Lemma A.9, pure order theory].** Cut the cyclically bitonic temporal order at FT. Both
  anchors lie in the increasing phase, and the out-of-order contacts form one fan prefix of 𝒜 and one fan suffix of
  ℬ. These are exactly the migrations in §5, so |R| ≤ 1 and len ≥ ζ, a contradiction.
- [N] consistency check: the uncertified local optima found by random search (Z-shaped paths) all have
  len ≥ 1.155ζ. That is above the five-point barrier, so they are allowed to be "exceptional".

## 7. Audit of the results imported from T–D

The only triangle-specific inputs, each checked here, are:
- the escape criterion with general weights;
- the one-segment case;
- h_max < w;
- the arm clearance at the support contact;
- the separation of the corner atoms from the continuous blocks.

The gnomon is symmetric and our triangle need not be, so every use of reflection had to be re-checked.

| T–D result | Uses the triangle? | Status for T(α, β) |
|---|---|---|
| Lemma 3.1 (reflection invariance) | yes: G is symmetric | **Replaced**: P escapes T(α, β) ⇔ σP escapes T(β, α). Every use below runs the argument for the pair {T(α, β), T(β, α)}; the region and all the lemmas proved here are symmetric. |
| Lemma 3.2 (escape criterion) | weights only | Holds with weights (sin(α+β), sin β, sin α) and offset sin α sin β. The proof (an explicit translation via Cramer's rule, determinant ±sin of a side angle ≠ 0) is unchanged. |
| Lemmas 4.1, 4.2 (aggregation, Abel summation) | no | verbatim |
| Prop. A.1 (standard polygonal reduction) | only via continuity and monotonicity of Φ(conv ·) = min_t(LHS of the criterion) | verbatim: Φ is 1-Lipschitz in Hausdorff distance (up to the factor 1 + p + q), positively homogeneous and monotone under hull inclusion |
| Lemma A.2 (endpoint peeling, cyclic bitonicity) | no | verbatim |
| Lemma A.4 (outer cap) | no | verbatim |
| Lemma A.5 (two-gap estimate) | no; needs an admissible class closed under hull-enlarging replacements with no more segments | the escape class is monotone under hull inclusion, so verbatim |
| Theorem A.6 (Λ-configuration) | no | verbatim |
| Lemma A.7 (selected Λ-gap) | only L < C | gives h < ζ/(1+√2) = 0.94370 < 1 = w |
| §A.3 placement | the arms | left arm x = y·cot α, right arm x = c_T − y·cot β with c_T = cot α + cot β. The clearance at B is r(B) = c_T(1 − y_B) > 0 since y_B ≤ h < 1. The translation argument (Δx > Δy·cot α, Δx + Δy·cot β < min r) is unchanged. Right-arm support is the left-arm case for T(β, α) via σ. |
| Lemma A.8 (outer-order exclusion) | yes | **Replaced** by §6 (certified). Its constraints add only x_F ≥ 0 and x_M ≥ h cot α, which hold because the path lies right of the supporting left arm. T–D's orientation x_F ≤ x_T is obtained by time reversal, which preserves the set of 14 exceptional orders and the conclusion. |
| Ledger frame (reflection in the gap line) | T–D need it because their atom points up | **Not needed**: our atom is at −90°, the outward normal of a lower gap, which is already the metric frame. The arm outward normals (−sin α, cos α) and (sin β, cos β) are exactly the corner-atom directions 90° + α and 90° − β. In fan order they lie on either side of the M-direction 90°, giving (A.16): F < Z_q ≤ M ≤ Z_p < T. If the complementary chain F → M → T is traversed CW rather than CCW, apply σ (→ T(β, α)). |
| Lemma A.9 (anchored sweep) | no (order theory) | verbatim |
| Lemma A.10 (fan-to-ledger interface) | block order | Needs every continuous block to lie outside the window between the corner atoms. The B-arc ends at 90° − 2ψ ≤ 90° − β and the A-arc starts at 90° + 2ψ ≥ 90° + α, true since α, β ≤ 2φ < 2ψ. Then 𝒜 is everything before Z_q and ℬ everything after Z_p, and the migrations are those of Lemma 5.1. Equal-rank pieces (same vertex) and atom splits at an exposed edge are handled exactly as in T–D. |
| Prop. 5.1, one-segment case | side lengths | a segment escapes iff ℓ ≥ c_T = cot α + cot β ≥ 2 cot ψ = 3.833 > ζ (cot is convex, so the minimum on α + β ≤ 2ψ is at α = β = ψ) |

**Proof of Theorem A (assembled).**
1. E ≤ ζw by §1.
2. Suppose a shorter escape path exists. Prop. A.1 gives a standard polygonal minimiser η with len η < ζ.
3. η is not one segment (§3).
4. If η is convex, §4 gives len η ≥ ζ.
5. If η is non-convex, the Λ-gap gives h < 1. The certified exclusion (§6) puts both arm contacts strictly inside
   (F, T). The sweep then gives a fan order with one prefix and one suffix migration, and Lemma 5.1 bounds every
   ledger state, so len η ≥ ζ.
6. Either way len η ≥ ζ, a contradiction. □

## 8. Status
- Every step is now either analytic, imported verbatim with the check above, or rigorously computer-certified
  (§6, exact rationals plus interval constants).
- The remaining numerical checks (angular-ledger map, migration test, competitor scans) are cross-checks only and
  are not used in the proof.
- **Lean 4 (lean/, Mathlib, Lean v4.37.0-rc2): compiled, no `sorry`.**
  - `LIF.five_point_exclusion` proves the §6 exclusion in trig-free k-space form. For all real kL, kR ≥ 1.52 with
    kL·kR − 1 ≥ 0.69(kL + kR), every z with h ≤ 0.95, and all 14 exceptional orders, the chain is longer than 2.29.
    `LIF.five_point_exclusion_kernel` (lean/LeanCert/Kernel.lean) does the finite check entirely in the kernel
    (`decide +kernel`, 27 chunks, about 17 min): **it uses only the standard axioms propext, Classical.choice and
    Quot.sound; no `native_decide`.** A faster `native_decide` variant, `five_point_exclusion`, is also kept.
  - The soundness chain uses only the standard axioms: Cauchy–Schwarz per chord, affinity, the closed-form domain
    minimum, the corner lemma for k-boxes, the ℚ→ℝ cast, and coverage, including the unbounded tail.
  - `Identities.lean` proves (I1) and (I2) from the cubic, the corner identity, the corner-state identity and the
    sum-to-product mass identity, all with the standard axioms only.
  - `Order.lean` proves the order theory of §6 (standard axioms only):
    - T–D Lemma A.2 in combinatorial form: a non-crossing Hamiltonian path moves only between cyclically adjacent
      remaining vertices;
    - the remaining sets are intervals with the current vertex at an end, hence no valley and unimodal times;
    - the three phases (A.15) for every gap position;
    - T–D Lemma A.9 (anchored sweep: anchors central, one prefix, one suffix, the rest in fan order).
    - The geometric inputs, not formalised, are that a standard path is simple and that chords of a convex polygon
      cross iff their endpoints alternate.
  - Elementary links kept outside Lean: cot 2φ = 1.5260 ≥ 1.52, cot 2ψ = 0.6973 ≥ 0.69, ζ < 2.29, and
    2.29/(1+√2) = 0.9486 ≤ 0.95.
- Recommended before circulating:
  1. an independent line-by-line read of §4–§6 against T–D;
  2. ~~extending the Lean development to the order-theoretic lemmas (A.2, A.9)~~ (done, Order.lean);
  3. a figure set (curve, walk, migrated walk, certificate cells).
