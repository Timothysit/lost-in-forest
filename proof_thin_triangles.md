# Thin triangles escape like strips: proof outline (2026-12-13)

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
triangle's shape; **[N]** verified numerically, still to be certified (interval arithmetic, or explicit dual
certificates).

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

## 5. Ledger with migrations (analogue of T–D Lemma 4.4) [A + N]
- Allowed walks: P, ½Z₀, (A∖P), Z_q, Z_p, (B∖S), ½Z₀, S. Here 𝒜 = (A-window, B-arc) is the sector before the
  corner atoms, ℬ = (A-arc, B-window) the sector after, P is a prefix of 𝒜 and S a suffix of ℬ.
- **Prefix [A].** The scalar mass of 𝒜 is (1 + p + q)·(90° − φ − 2ψ) ≤ (1 + sec ψ)·0.3189 = 0.679 < 1, since
  p + q = cos((α−β)/2)/cos((α+β)/2) ≤ sec ψ. So the states while P is removed lie in the disk, by the triangle
  inequality. After ½Z₀ the state equals an unmigrated state, as in T–D.
- **Suffix.** Use the reversal-and-reflection trick of T–D, reducing to the prefix case for T(β, α).
- [N] check: migrated_ledger_max() over 468 triangles. Migration never increases max|R| (difference ≤ 1e-15).

## 6. Non-convex paths: rigidity (analogue of T–D Prop. 5.1)
- **Λ-gap [T–D Lemma A.7 + Lemma A.5 + Theorem A.6].** A non-convex standard minimiser has a gap FT, an
  opposite hull vertex M with F ≺ M ≺ T, and len ≥ (1+√2)h. Since len < ζ, h < h_max = ζ/(1+√2) = 0.9437 < 1 = w.
- **Placements (as T–D §A.3).**
  - Put T's longest side on the gap line, with the path on the triangle's side. Since h < 1, the apex is clear.
  - Slide until the arm at the α end supports the path (contact B); the other arm must then be crossed (point D).
  - Repeat with the roles of the arms exchanged, which is the same as the configuration for T(β, α).
- **Outer-order exclusion — CERTIFIED (certify_fivepoint.py, results/fivepoint_certificate.json).**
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

## 7. What remains for a complete, rigorous proof
1. ~~Certify §6's outer-order exclusion over the continuum of (α, β)~~ — done (certify_fivepoint.py): rigorous,
   with exact rational arithmetic plus interval constants. The worst bound is 2.4534 > ζ.
2. **Write the suffix-migration argument of §5 in full.** Check that reversal plus reflection maps the T(α, β)
   walk to the T(β, α) walk, including where the half-atoms sit.
3. ~~Prove (I1) and (I2) symbolically~~ — done in §0: both are equivalent to Zalgaller's cubic.
4. **Re-check the T–D lemmas imported verbatim** (A.1, A.2, A.4, A.5, A.6, A.7, A.9) against the general-triangle
   setting. The only triangle-specific inputs are the one-segment case, h_max < w, and the clearance r(B) > 0,
   which needs h < w.
5. Optional: formalise the finite checks (T–D used Lean 4).
