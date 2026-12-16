# The shortest escape path from a thin triangular forest: proof (2026-12-13; revised after two independent reviews)

**Theorem A.** Let T be a triangle whose longest side has end angles α, β, and let w be its minimum width (the
altitude onto the longest side). If

  α + β ≤ 2ψ (= 55.1107°) and max(α, β) ≤ 2φ (= 33.2369°),

then E(T) = ζ·w, and Zalgaller's strip curve scaled by w is a shortest escape path. Here
φ = arcsin(1/6 + (4/3)·sin(arcsin(17/64)/3)), tan ψ = sec φ / 2, and ζ = 2.27829164…

**Sharpness.**
- The arc constraint max(α, β) ≤ 2φ is sharp, and this is proved in §9 (Proposition S): for
  0 < α < 2φ < β < 90° − φ, the scaled Zalgaller curve can be strictly shortened, so E(T) < ζ·w.
- The corner constraint α + β ≤ 2ψ is also sharp, proved in §10 (Proposition C): for α + β > 2ψ with α, β ≤ 2φ, an
  explicit corner deformation built from the calibration's corner state shortens the curve. One uniform slack bound
  is computer-certified in interval arithmetic.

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
- "Escape" means: no copy of P under a proper rigid motion (rotation plus translation) fits in the interior of T.
  Zalgaller's curve is mirror-symmetric, so Theorem A also holds when reflections are allowed.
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
  two endpoints.
- On the candidate this split is forced. At the end of the path the y-component of R must equal −cos φ, which gives
  f = ½ using μ = 2 sin 2ψ. (I2), cos 2ψ = 2 sin φ, makes the x-component equal −sin φ, so that state lies on the unit
  circle.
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
- **Ties at exposed edges.**
  - A continuous block has measure 0 at any single edge normal.
  - Z₀ is split equally between the two gap endpoints.
  - If Z_q or Z_p points along the normal of an exposed edge, it can be assigned to either endpoint of that edge. Both
    choices keep the vertex-boundary states among the walk's states.
- [N] cross-check: angular_ledger() on a 1° grid of 2176 triangles gives max|R| ≤ 1 exactly on the region, with
  0 mismatches.

## 5. Ledger with migrations (analogue of T–D Lemma 4.4) [A]
Notation:
- W(α, β) = (½Z₀, 𝒜, Z_q, Z_p, ℬ, ½Z₀) is the walk of §4. Here 𝒜 = (A-window, B-arc) is the sector before the
  corner atoms and ℬ = (A-arc, B-window) the sector after. The atom is split evenly, so both halves equal ½μ·u_{−90°}.
- Since the vectors sum to 0, the state after removing a set X of vectors is R = −Σ_{v∈X} v.

**Lemma 5.1.** Let T = T(α, β) lie in the region. Take
- a fan prefix P of 𝒜, split as P = P₀ ⊔ P₁ with P₀ a fan prefix of P; and
- a fan suffix S of ℬ, split as S = S₁ ⊔ S₀ with S₀ a fan suffix of S.

Blocks may be subdivided arbitrarily. Consider any walk of the form

  (P₁ in any order, ½Z₀ + P₀, 𝒜∖P, Z_q, Z_p, ℬ∖S, ½Z₀ + S₀, S₁ in any order),

where ½Z₀ + P₀ is removed in one step (at the vertex F) and ½Z₀ + S₀ in one step (at the vertex T). Then every state
has |R| ≤ 1.

*How the sweep produces this form* (§6):
- P₀ and S₀ are the interior normal-cone vectors of F and T. They share their vertex, and their time, with the
  half-atoms there.
- P₁ is the set of contacts visited before F (t(X) < t(F)), and S₁ the set visited after T (t(X) > t(T)).
- T–D Lemma A.9 (`prefix_closed`, `suffix_closed` in Order.lean) says these sets are a fan prefix of 𝒜 and a fan
  suffix of ℬ. Inside them, though, the temporal order is the deque order, not the fan order. That is why the lemma
  allows any order.

*Proof.* Split the states into three consecutive groups.

1. **Early states: while P₁ is removed, before F.**
   - Such a state is −Σ_{v∈X} v for a subset X ⊆ P₁ ⊆ 𝒜, in whatever order P₁ is removed. Its norm is at most the
     scalar mass of 𝒜.
   - That mass is (p + q + 1)·W, where W = π/2 − φ − 2ψ = 0.31889.
   - p + q = (sin α + sin β)/sin(α + β) = cos((α−β)/2)/cos((α+β)/2) ≤ sec ψ = 1.12795, because α + β ≤ 2ψ.
   - So the mass is ≤ 2.12795 · 0.31889 = 0.67858 < 1.
2. **Middle states: from just after F until just before T.**
   - Just after F, the removed set is ½Z₀ ∪ P₀ ∪ P₁ = ½Z₀ ∪ P. This is exactly a fan prefix of W(α, β).
   - From then on the remaining contacts are removed in weak fan order (Order.lean: `remaining_ordered`). S and the
     second ½Z₀ stay pending throughout.
   - So every middle state, including the one just before T (pending set ½Z₀ ∪ S), is a state of W(α, β), and
     |R| ≤ 1 by §4.
3. **Late states: just after T and later.**
   - The pending set is a subset Y ⊆ S₁ ⊆ ℬ. The state is +Σ_{v∈Y} v, so its norm is at most the scalar mass of ℬ.
     That mass is also (p + q + 1)·W ≤ 0.67858 < 1. □

This direct bound replaces the earlier reduction of the late states, by time reversal plus reflection, to the early
states for T(β, α). That symmetry is still used for the A-window in §4 (next remark).

**The symmetry σ ∘ reverse.**
- Reversing a walk replaces the state after k removals by minus the state after n − k removals, so norms are
  unchanged.
- Let σ be the reflection (x, y) ↦ (−x, y). It fixes the gap normal −90° and the atom, and maps u_θ to u_{180°−θ}. It
  therefore reverses CCW angular order and preserves norms.
- σ maps ν to itself: the B-arc normals [φ, 90°−2ψ] go to the A-arc normals [90°+2ψ, 180°−φ].
- For a source t, put t′ = 180° − t. Then σ sends the triple (u_t, p·u_{t+π+α}, q·u_{t+π−β}) to
  (u_{t′}, p·u_{t′+π−α}, q·u_{t′+π+β}). This is exactly the triple of T(β, α) at t′, with p′ = q and q′ = p.
- Hence σ(reverse W(α, β)) = W(β, α), block by block, with σ(reverse ℬ) = 𝒜′. This was checked numerically to
  1e-12.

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
- **Anchored sweep [T–D Lemma A.9, pure order theory; Order.lean].** Cut the cyclically bitonic temporal order at
  FT. Both anchors lie in the increasing phase.
  - The contacts visited before F form a fan prefix P₁ of 𝒜. They are visited in deque order, not fan order.
  - The contacts visited after T form a fan suffix S₁ of ℬ, also in deque order.
  - F's own interior cone vectors P₀ are removed together with the first ½Z₀; T's, S₀, together with the second.
  - The remaining contacts are visited in weak fan order.
  - So the ledger walk has exactly the form of Lemma 5.1, giving |R| ≤ 1 and len ≥ ζ, a contradiction.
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
| Lemma 3.2 (escape criterion) | weights only | Holds with weights (sin(α+β), sin β, sin α) and offset sin(α+β) under the normalisation w = 1 (equivalently, offset c_T·sin α·sin β for base length c_T). The proof (an explicit translation via Cramer's rule, determinant ±sin of a side angle ≠ 0) is unchanged. |
| Lemmas 4.1, 4.2 (aggregation, Abel summation) | no | verbatim |
| Prop. A.1 (standard polygonal reduction) | only via continuity and monotonicity of Φ(conv ·) = min_t(LHS of the criterion) | verbatim: Φ is 1-Lipschitz in Hausdorff distance (up to the factor 1 + p + q), positively homogeneous and monotone under hull inclusion |
| Lemma A.2 (endpoint peeling, cyclic bitonicity) | no | verbatim |
| Lemma A.4 (outer cap) | no | verbatim |
| Lemma A.5 (two-gap estimate) | no; needs an admissible class closed under hull-enlarging replacements with no more segments | the escape class is monotone under hull inclusion, so verbatim |
| Theorem A.6 (Λ-configuration) | no | verbatim |
| Lemma A.7 (selected Λ-gap) | only L < C | gives h < ζ/(1+√2) = 0.94370 < 1 = w |
| §A.3 placement | the arms | left arm x = y·cot α, right arm x = c_T − y·cot β with c_T = cot α + cot β. The clearance at B is r(B) = c_T(1 − y_B) > 0 since y_B ≤ h < 1. The translation argument (Δx > Δy·cot α, Δx + Δy·cot β < min r) is unchanged. Right-arm support is the left-arm case for T(β, α) via σ. |
| Lemma A.8 (outer-order exclusion) | yes | **Replaced** by §6 (certified). Its constraints add only x_F ≥ 0 and x_M ≥ h cot α, which hold because the path lies right of the supporting left arm. T–D's orientation x_F ≤ x_T is obtained by time reversal, which preserves the set of 14 exceptional orders and the conclusion. |
| Ledger frame (reflection in the gap line) | T–D need it because their atom points up | **Not needed**: our atom is at −90°, the outward normal of a lower gap, which is already the metric frame. The arm outward normals (−sin α, cos α) and (sin β, cos β) are exactly the corner-atom directions 90° + α and 90° − β. In fan order they lie on either side of the M-direction 90°, giving (A.16): F < Z_q ≤ M ≤ Z_p < T. If the complementary chain F → M → T is traversed CW rather than CCW, apply σ (→ T(β, α)) *before* making the two placements. Then both placements are made directly in the CCW frame, with x_T < x_F and t(F) < t(M) < t(T), and no anchor has to be tracked across σ. Placement 1 (left-arm support) uses time reversal to match the certificate's x_F ≤ x_T convention; placement 2, reflected by σ, already has x_{σF} < x_{σT}. |
| Lemma A.9 (anchored sweep) | no (order theory) | verbatim |
| Lemma A.10 (fan-to-ledger interface) | block order | Needs every continuous block to lie outside the window between the corner atoms. The B-arc ends at 90° − 2ψ ≤ 90° − β and the A-arc starts at 90° + 2ψ ≥ 90° + α, true since α, β ≤ 2φ < 2ψ. Then 𝒜 is everything before Z_q and ℬ everything after Z_p. The sorted walk is (P₁, ½Z₀ + P₀, 𝒜∖P, Z_q, Z_p, ℬ∖S, ½Z₀ + S₀, S₁), with P₁ and S₁ in deque order: exactly the form of Lemma 5.1. Equal-rank pieces (same vertex) and atom splits at an exposed edge are handled exactly as in T–D. |
| Prop. 5.1, one-segment case | side lengths | a segment escapes iff ℓ ≥ c_T = cot α + cot β ≥ 2 cot ψ = 3.833 > ζ (cot is convex, so the minimum on α + β ≤ 2ψ is at α = β = ψ) |

**Line-by-line check of T–D Lemmas A.4–A.7 (2026-12-13).** The proofs were read in full; the step-by-step record is
below.

- **Lemma A.4 (outer cap).** Pure geometry of the path and its hull; no triangle appears.
  - *Second gap.* After C₁ is removed, C₂ is an end of the remaining interval and stays so until selected. L₁ is
    C₂'s predecessor, and L₁ ≠ C₁ because C₁C₂ is a gap. After L₁ the ends are L₂ and C₂, with L₂ ≠ C₂ because C₂
    is not terminal. Hence L₁L₂ is never traversed. All of this follows from the deque order (Order.lean).
  - *Hull containment in case (R).* Every vertex of the chain C₁ → L₁ that avoids C₂ is gone by time L₁; the
    remaining set is the arc C₂ … L₂. Then ∂conv(H ∪ {E}) = [E, C₁] ∪ C ∪ [L₁, E], with C₂ and L₂ on the segments.
  - *Segment count.* The suffix after L₁ has ≥ 2 segments and the cap adds 1.
  - The "reflect in a vertical line" step is an isometry of the path alone.
- **Lemma A.5 (two-gap estimate).** Uses only a class of paths closed under replacements with no more segments and
  a larger hull. The escape class of T(α, β) has this property, since the escape criterion is monotone in h.
  - *WLOG step.* Transporting by an isometry or time reversal maps the escape class of T to that of the image
    triangle. That class has the same closure property and the image path is minimal in it, so the abstract lemma
    is unaffected by T being scalene.
  - *Parallel case.* Three disjoint strip crossings give length ≥ 3h.
  - *Excluding (L).* The CCW edge directions from L₂→L₁ round to C₁→C₂ lie in [π, 2π], so the arch's height is at
    most (L₁)_y < (L₂)_y ≤ h. This contradicts M lying on the arch.
  - *Step (i).* Otherwise the cap [L₁, P] would be shorter, since |L₁P| < |L₁C₂|.
  - *Step (ii).* |L₁E| ≥ |L₁C₂| + |C₂L₂| and |L₁L₂′|² = t₁² + t₂² − 2t₁t₂·cos 2θ ≤ t₁² together give θ < π/4.
  - *Step (iii).* det(M′, M) = −2d₀h and det(M′, L₂′) = t₂(d₀ sin θ − h cos θ) ≥ 0. The distance from M to the line
    EM′ is 2hd₀/√(d₀² + h²) ≥ √2·h because d₀ > h. Adding C₁ ⇝ M (length ≥ h) gives (1+√2)h.
- **Theorem A.6 (Λ-configuration).** A published result: Coulton–Movshovich, Geom. Dedicata 123 (2006), Theorem 5.1;
  also Alexander–Wetzel–Wichiramala, arXiv 1907.06155. The second proof was read: its polygonal argument is a
  discrete crossing of two monotone angle functions and is correct in substance, but terse. **For the case used
  here, standard paths, it is re-proved below (Lemma A.6′)**, so the proof no longer depends on the citation.
- **Lemma A.7 (selected Λ-gap).**
  - Standard paths have positive width.
  - The two Λ-points on one support line are the endpoints of an untraversed hull edge: a traversed collinear segment
    would force M onto that line.
  - M can be taken to be a hull vertex.
  - At least one gap endpoint is non-terminal, otherwise the path is convex (Lemma A.2).
  - The only triangle input is L < ζ, giving h < ζ/(1+√2) = 0.9437 < w.
- **Verdict.** No step uses the triangle's shape or symmetry. The proofs check out as written. Theorem A.6 is
  replaced by Lemma A.6′, proved below.
- T–D's own Lean development covers the metric core of A.5, i.e. steps (ii) and (iii). Its planar combinatorics
  (excluding (L), and the surgery of A.4) are prose in T–D and were checked by hand here.

**Lemma A.6′ (Λ-configuration for standard paths).** Let η be a standard path with n ≥ 3 hull vertices. Then some
gap FT (F ≺ T) and some hull vertex M on the parallel opposite support line satisfy F ≺ M ≺ T.

*Set-up.*
- Label the hull vertices 0, …, m counterclockwise from the start. Edge e_g joins g and g + 1, with e_m = (m, 0).
- The outward-normal angles lift to θ₀ < … < θ_m < θ₀ + 2π, and vertex k ≥ 1 has normal cone [θ_{k−1}, θ_k].
- Each exterior angle is < π: θ₀ + 2π − θ_m < π at the start, and θ_k − θ_{k−1} < π at k ≥ 1.

*Frontier argument.*
- By Order.lean `suffix_ivl`, after each step the unvisited vertices form an interval [l, r] ⊆ [1, m], and each step
  removes l or r.
- The visited region is bounded by the frontier edges e_{l−1} (upper side) and e_r (lower side). Put
  f = θ_{l−1} + π − θ_r.
- Each step raises l or lowers r, so f increases.
- **Start.** Initially [l, r] = [1, m], so f = θ₀ + π − θ_m < 0.
- **End.** If f stayed negative until one vertex c remained, then l = r = c gives f = θ_{c−1} + π − θ_c > 0, a
  contradiction.
- So at some step f first becomes ≥ 0. Let c be the vertex removed at that step.
  - **If c = l:** the other frontier e_r is unchanged, and θ_{l−1} + π < θ_r ≤ θ_l + π. So θ_r − π lies in
    [θ_{c−1}, θ_c], the normal cone of c. The edge e_r has its far end r + 1 (or 0) already visited and r still
    unvisited. So e_r is a gap, and c is visited strictly between its two ends.
  - **If c = r:** symmetrically, θ_{r−1} ≤ θ_{l−1} + π < θ_r. So c supports the antipode of e_{l−1}, whose end l − 1
    is visited and whose end l is not.
- In both cases M = c lies on the support line parallel to the gap, on the opposite side, and F ≺ M ≺ T. □

*Lean.* This is `LIF.lambda_configuration` in lean/LeanCert/Lambda.lean, which uses only the standard axioms. Its
hypotheses are the start and turn inequalities above. It does not need the first step to go to vertex 1.

*Earlier, longer proof.* The run decomposition (runs alternate between the chains, each gap's arch is the run between
its neighbouring edges, then a crossing of the two monotone angle sequences) reaches the same conclusion. It is kept
in lambda_check.py as a second construction.

*Check (lambda_check.py).* 20,000 random pairs (strictly convex polygon with n = 3 … 11, random deque path). Both
constructions (frontier and runs) select a valid Λ-gap in every case, and brute force confirms one exists.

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

**Second independent review (REVIEW_NOTES_2.md, 2026-12-13).**
- Scope: Propositions C and S, Lemma A.6′ and Lambda.lean, the T–D A.4–A.7 audit, and the round-1 fixes.
- Verdict: all items ✔.
- Every fix has been applied:
  - the typo in Prop. S case 3 (θ ≡ t + π);
  - hardening of corner_slack_iv.py: exact arb balls via `union`, the arb strict predicate for certification, and
    arc points clamped strictly inside the arcs. Re-run: 207,310 boxes certified, worst margin 7.8·10⁻⁷ above 1.02;
  - the q < 1 justification in Prop. C, step 1.

**First independent review (REVIEW_NOTES.md, 2026-12-13).**
- Verdicts: ✔ on A2, A3, A5, A6, B and C2.
- Every fix has been applied:
  - the Lemma 5.1 / sweep interface (deque order inside the migrated sets; F's and T's cone vectors removed with the
    half-atoms);
  - the Lemma 3.2 offset typo;
  - softened sharpness wording;
  - the f = ½ explanation;
  - exposed-edge ties;
  - numerical nits.
- Residual items:
  1. ~~The internal proofs of T–D Lemmas A.4–A.7 had not been re-read~~: they have now been checked line by line
     (§7, "Line-by-line check"). There is no dependence on the triangle's shape. The Λ-configuration theorem is
     re-proved for standard paths as Lemma A.6′, so the argument has no remaining external geometric dependency.
  2. ~~A rigorous sharpness argument for the boundary max(α, β) ≤ 2φ~~: written up as Proposition S (§9),
     following the reviewer's sketch.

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
    - The Λ-configuration theorem for standard paths (Lemma A.6′), in Lambda.lean.
    - The geometric inputs, not formalised, are that a standard path is simple and that chords of a convex polygon
      cross iff their endpoints alternate.
  - `Constants.lean` and `Angles.lean` remove the elementary links below: ζ < 2.29, cot 2φ ≥ 1.52,
    cot 2ψ ≥ 0.69, 2.29/(1+√2) ≤ 0.95 and the angle-to-k-region map are now all proved in Lean from the defining
    properties of φ and ψ (`five_point_exclusion_angles`). `Sharpness.lean` checks the identities of §9 and §10.
  - Elementary links formerly kept outside Lean: cot 2φ = 1.5260 ≥ 1.52, cot 2ψ = 0.6973 ≥ 0.69, ζ < 2.29, and
    2.29/(1+√2) = 0.9486 ≤ 0.95.
- Recommended before circulating:
  1. an independent line-by-line read of §4–§6 against T–D;
  2. ~~extending the Lean development to the order-theoretic lemmas (A.2, A.9)~~ (done, Order.lean);
  3. a figure set (curve, walk, migrated walk, certificate cells).

## 9. Sharpness of the arc constraint [A]

**Proposition S.** Let 0 < α < 2φ < β < 90° − φ. Then the scaled Zalgaller curve is not a shortest escape path for
T = T(α, β): there is a strictly shorter one, so E(T) < ζ·w.

The hypotheses ensure that the side with end angles α, β is the longest, since α + 2β < 2φ + 180° − 2φ = 180°. They
do not involve α + β ≤ 2ψ. So for every α ∈ (0, 2φ), the region cannot be enlarged past β = 2φ.

*Set-up.* Normalise w = 1. Let Γ be Zalgaller's curve in the frame of §0: B = 0, A = (sec φ, 0), C = (tan ψ, 1). Let
T₁′ = A + u_{180°−φ} be the end of the A-arc, where the final segment T₁′B begins. Write h for the support function of
conv Γ and

  F(t) = h(t) + p·h(t+π+α) + q·h(t+π−β),  with p = sin β / sin(α+β), q = sin α / sin(α+β).

Γ escapes T, so F ≥ 1 everywhere (§1–§2).

*Construction.* Fix 0 < ε < min(α, β − 2φ, 90° − φ − β, 90° − φ − 2ψ). Let Γ_ε be Γ with the piece of the B-arc of
normals (φ, φ + ε) replaced by its chord.
- **Length.** The piece is an arc of the unit circle about B, so the length drops by ε − 2 sin(ε/2) > 0.
- **Support function.** Each point of that arc supports only its own normal direction. So h_ε = h outside
  I = (φ, φ + ε).
- **Inside I.** The nearer chord endpoint is within angle ε/2 of the direction, so 0 ≤ h − h_ε ≤ 1 − cos(ε/2).
- **So:** F_ε(t) = F(t) unless one of the three directions t, t+π+α, t+π−β lies in I. In that case
  F_ε(t) ≥ F(t) − (1 + p + q)(1 − cos(ε/2)).

It therefore suffices to give a lower bound on F(t) − 1 that does not depend on ε, in each of the three cases. Two
facts are used:
- **(W)** Since h is sublinear and p·u_{t+π+α} + q·u_{t+π−β} = u_{t+π}, we have F(t) ≥ h(t) + h(t+π) = width(t).
  Also width(θ) ≥ (P − Q)·u_θ for any two points P, Q of Γ.
- **(G) Gain lemma.** For θ = 180° − φ − δ, T₁′·u_θ − B·u_θ = tan φ · sin δ. (T₁′B is tangent to the A-circle at
  T₁′, has length tan φ, and its outward normal is 180° − φ.)

**Case 1: t ∈ I.**
- t is a B-arc normal and t + π ∈ [180° + φ, 180° + φ + ε] lies in B's normal cone [180° − φ, 270°]. So
  h(t) + h(t+π) = 1 and h(t+π) = B·u_{t+π}.
- By balance, F(t) − 1 = p·[h(t+π+α) − B·u_{t+π+α}] + q·[h(t+π−β) − B·u_{t+π−β}].
- The first bracket is ≥ 0. Write t + π − β = 180° − φ − δ with δ = β − φ − t ∈ [β − 2φ − ε, β − 2φ] ⊂ (0°, 90°).
  By (G), the second bracket is ≥ tan φ · sin δ.
- Hence F(t) − 1 ≥ q · tan φ · sin(β − 2φ − ε) > 0. **This is the only case that uses β > 2φ:** for β ≤ 2φ the
  direction t + π − β stays in B's cone and the slack vanishes, which is the tightness behind Theorem A.

**Case 2: t + π + α ∈ I.**
- The width direction is θ ≡ t + π ∈ (φ − α, φ − α + ε) ⊂ (−φ, φ), using ε < α < 2φ.
- By (W) with A, B: F(t) ≥ sec φ · cos θ ≥ sec φ · min(cos(φ − α + ε), cos(φ − α)) > 1.

**Case 3: t + π − β ∈ I.**
- The width direction is θ ≡ t + π ∈ (φ + β, φ + β + ε) ⊂ (3φ, 90°) ⊂ (90° − 2ψ, 90°), using 3φ = 49.9° > 90° − 2ψ =
  34.9° and φ + β + ε < 90°.
- By (W) with C, B: F(t) ≥ tan ψ cos θ + sin θ = sec ψ · sin(θ + ψ).
- Here θ + ψ ∈ (90° − ψ, 90° + ψ), so sin(θ + ψ) > cos ψ. Hence F(t) ≥ sec ψ · min over θ̄ ∈ {φ+β, φ+β+ε} of
  sin(θ̄ + ψ), which is > 1.

*Conclusion.*
- In all three cases, F(t) − 1 is bounded below by a positive number that does not depend on ε.
  (Each bound is an infimum over an interval that shrinks with ε, so the value computed at any fixed ε₀ holds for all
  ε ≤ ε₀.)
- The loss (1 + p + q)(1 − cos(ε/2)) is O(ε²).
- So for small ε, F_ε ≥ 1 everywhere: Γ_ε escapes T and is shorter than Γ. □

*Numerical check (sharpness_arc.py).*
- The gain lemma holds to 3e-16.
- For T(10°, 2φ+1°), T(25°, 2φ+0.5°), T(1°, 36°), T(30°, 40°) and T(15°, 70°):
  - the three slack bounds exceed the O(ε²) loss by factors of 60 to 10⁴;
  - the cut curve satisfies min_t F_ε = 1.00000000;
  - its length drops by ε − 2 sin(ε/2), as predicted.

*Remark (the corner constraint).* Cutting the corner C alone does not work: the constraint at t = −90° is tight, and
the cut lowers it. The fix is a coordinated corner deformation whose first-order direction is the calibration's
corner state; see §10.

## 10. Sharpness of the corner constraint [A + C]

**Proposition C.** Let α + β > 2ψ with α, β ≤ 2φ. Then the scaled Zalgaller curve is not a shortest escape path for
T(α, β), so E(T) < ζ·w.

Together with Proposition S (§9), every boundary point of the region in Theorem A has triangles arbitrarily close to
it, just outside, with E(T) < ζ·w. So neither constraint can be weakened.

*Set-up.*
- Normalise w = 1 and use the frame of §0: B = 0, A = (sec φ, 0), C = (tan ψ, 1).
- d₁ = (−cos 2ψ, sin 2ψ) is the direction of T₂ → C and d₂ = (−cos 2ψ, −sin 2ψ) that of C → T₂′. Also
  |T₂C| = |CT₂′| = tan ψ and μ = 2 sin 2ψ.
- Write u_A = u_{90°+α}, u_B = u_{90°−β}, κ₁ = qμ·sin(2ψ − β) and κ₂ = pμ·sin(2ψ − α).

**Step 1: the ledger state is the witness.**
- Let X = d₁ − qμ·u_B, the intermediate corner state of §4. Since d₁ − d₂ = μ·u₉₀ = μ(p·u_A + q·u_B), also
  X = d₂ + pμ·u_A.
- Hence X·d₁ = 1 − κ₁ and X·d₂ = 1 − κ₂.
- By the corner identity of §4, |X| > 1 ⇔ α + β > 2ψ.
- Write X = λ₁d₁ + λ₂d₂. Solving gives λ₂ = (qμ/2)(sin β / cos 2ψ + cos β / sin 2ψ) > 0 and
  λ₁ = 1 − q·cos(2ψ + β)/cos 2ψ > 1 − q > 0. This uses 2ψ + β ≤ 2ψ + 2φ = 88.3° < 90°, so 0 < cos(2ψ + β) < cos 2ψ,
  and q = sin α / sin(α + β) < 1 because α < α + β ≤ 4φ ≈ 66.5° < 90°.

**Step 2: the deformation.**
- Fix η = |X|(|X| − 1)/(4μ) > 0 and set
  - w = p·λ₂·sin(2ψ − α) + q·λ₁·sin(2ψ − β) + η;
  - v₁ = −λ₁d₁ + w·e_y and v₂ = λ₂d₂ + w·e_y.
- For d > 0, let Γ_d be Γ with the corner path T₂ → C → T₂′ replaced by T₂ → C₁ → C₂ → T₂′, where C_i = C + d·v_i.
  Write h_d and F_d for its support function and constraint function.

**Lemma C1 (length).**
- Using |x + y| ≤ |x| + x̂·y + |y|²/(2|x|):

  len Γ_d − ζ ≤ d·(d₁·v₁ − d₂·v₂ + |v₂ − v₁|) + d²·(|v₁|² + |v₂|²)/(2 tan ψ).

- The first-order coefficient equals |X| − |X|² + μη = −¾|X|(|X| − 1) < 0. To see this:
  - d₁·v₁ − d₂·v₂ = −λ₁ − λ₂ + μw, and |v₂ − v₁| = |λ₁d₁ + λ₂d₂| = |X|.
  - λ₁ + λ₂ − μ(w − η) = λ₁(1 − κ₁) + λ₂(1 − κ₂) = λ₁X·d₁ + λ₂X·d₂ = |X|².
- So len Γ_d < ζ for small d.

**Lemma C2 (where h can decrease).**
- **Outside int cone(C) = (90° − 2ψ, 90° + 2ψ).** The support point of Γ is not C, or C ties with T₂ or T₂′. All
  such points remain in Γ_d. Hence h_d ≥ h there.
- **On cone(C).** h_d(θ) ≥ max(C₁·u_θ, C₂·u_θ) = h(θ) + d·max(v₁·u_θ, v₂·u_θ).
- **The loss zone.** Let θ = 90° − 2ψ + x. Then v₁·u_θ = −λ₁ sin x + w cos(2ψ − x) ≥ 0 whenever
  sin x ≤ (w/λ₁) cos 2ψ. Now w/λ₁ ≥ q·sin(2ψ − β) ≥ sin²(2ψ − 2φ) = 0.1388, so this holds for x ≤ 4.5°. The mirror
  argument with v₂ and w/λ₂ ≥ p·sin(2ψ − α) covers the other edge.
- So h can decrease only for θ ∈ Z₀ = [90° − 2ψ + 4.5°, 90° + 2ψ − 4.5°], and by at most d·max(|v₁|, |v₂|).

**Lemma C3 (near the atom direction).** Let t = −90° + τ with |τ| ≤ ψ. Use the points A, B, C₁, C₂ of Γ_d, and the
balance identity p·u_{90°+α+τ} + q·u_{90°−β+τ} = u_{90°+τ}:
- F_d(t) ≥ Ψ(τ) := max(0, sec φ · sin τ) + p·C₂·u_{90°+α+τ} + q·C₁·u_{90°−β+τ} = sec ψ · cos(|τ| − ψ) + d·E(τ).
  Here E(τ) = p·v₂·u_{90°+α+τ} + q·v₁·u_{90°−β+τ}, with E(0) = η by the choice of w, and
  |E(τ) − E(0)| ≤ K₁|τ| where K₁ = p|v₂| + q|v₁|.
- The function sec ψ · cos(|τ| − ψ) is concave in |τ| on [0, ψ], equals 1 at 0 and sec ψ at ψ. So it is
  ≥ 1 + (sec ψ − 1)|τ|/ψ.
- Hence F_d(t) ≥ 1 + dη + ((sec ψ − 1)/ψ − dK₁)|τ| ≥ 1, provided d ≤ (sec ψ − 1)/(ψK₁).

**Lemma C4 (uniform slack; certified in interval arithmetic, corner_slack_iv.py).** For all (α, β) with α, β ∈ [2ψ − 2φ, 2φ],
α + β ≥ 2ψ, and all t with |t + 90°| ≥ ψ (mod 360°) such that one of t, t + π + α, t + π − β lies in Z₀:

  F(t) ≥ 1 + 0.02.

How it is checked:
- It uses the exact support function of Γ (a maximum over A, B, C, the four arc endpoints, and the two unit arcs on
  their normal ranges).
- (α, β) runs over a grid of spacing 0.001 rad and t over spacing 0.0003 rad.
- Explicit Lipschitz bounds are used: |∂F/∂t| ≤ (1 + p + q)R and |∂F/∂α|, |∂F/∂β| ≤ (2/sin²2ψ + 1)R, with
  R = sec φ + 1.
- Membership in Z₀ and the cut |t + 90°| ≥ ψ are enlarged by the cell half-widths.
- Result (floating point, corner_slack_cert.py): over 20,299 parameter cells, min(F − 1 − Lipschitz error) =
  0.0288 ≥ 0.02 (runtime 1.5 min).
- **Rigorous version (corner_slack_iv.py, python-flint arb ball arithmetic, 80 bits).**
  - φ, ψ, the curve points, p and q are arb enclosures.
  - The parameter region (padded) is covered by 229 boxes of width ≈ 0.01 rad, and t by intervals of width 0.004.
  - On each 3-D box, h is bounded below by the maximum over curve pieces of the lower end of an enclosure. The pieces
    are A, C, the four arc endpoints, two extra points of conv Γ, and the whole-arc support when the angle ball lies
    in an arc's normal range. h ≥ 0 because B = 0 is on the curve.
  - Boxes are skipped only if, by outward-padded tests, no point satisfies the hypothesis. Others must have
    lower(F) ≥ 1.02, and are adaptively split until they do.
  - **Result:** all 207,310 checked boxes certified. The certificate lives in results/logs/corner_slack_iv.log.
  - **Negative control:** with target 1.15 the check fails (1,027 of 2,668 sampled cells fall below), so it is
    not vacuous.

*Conclusion.* Choose d > 0 smaller than each of
- the bound in Lemma C1 that makes the length drop;
- (sec ψ − 1)/(ψK₁), from Lemma C3;
- 0.02 / ((1 + p + q)·max(|v₁|, |v₂|)), from Lemmas C2 and C4.

Then every t falls into one of three cases:
- |t + 90°| ≤ ψ: Lemma C3 gives F_d(t) ≥ 1.
- Some direction of t lies in Z₀: F_d(t) ≥ F(t) − d(1 + p + q)max|v_i| ≥ 1.02 − 0.02.
- Otherwise h_d ≥ h on all three directions, so F_d(t) ≥ F(t) ≥ 1.

So Γ_d escapes T and is shorter than Γ. □

*Remark.* The proof explains why the corner boundary sits exactly at α + β = 2ψ. The calibration's corner state X
(§4) is also the first-order descent witness: a first-order improvement exists iff |X| > 1. Conversely, if
|X| ≤ 1, then z = X is a dual certificate with |z| ≤ 1, z·d₁ = 1 − κ₁ and z·d₂ = 1 − κ₂, and no such corner
deformation shortens the curve to first order.

*Numerical end-to-end check (corner_sharp.py).*
- Triangles: T(28.5°, 28.5°), T(27.8°, 27.8°), T(25°, 31°), T(23°, 33°), T(30°, 30°), T(32°, 32°), i.e. α + β − 2ψ
  from +0.49° to +8.89°.
- For d = 10⁻², 3·10⁻³ and 10⁻³, the deformed polyline has min_t F_d ≥ 1. Its length drops by amounts that match
  the first-order prediction as d → 0.
- |X| = 1 to 10⁻¹² on the boundary α + β = 2ψ.

## 11. Consequences for general convex forests [A]

**Monotonicity.** If K′ ⊆ K are convex, then E(K′) ≤ E(K). A path escaping K has no copy in int K, hence none in
int K′.

**Corollary G.** Let K be a compact convex set with minimum width w, and let L₁, L₂ be the two lines of a
minimum-width strip containing K. Suppose there are points P, Q ∈ K ∩ L₁ and V ∈ K ∩ L₂ such that the foot of V on
L₁ lies strictly between P and Q, at distances x and y from them, with

  x ≥ w·cot 2φ,  y ≥ w·cot 2φ,  and  xy − w² ≥ w(x + y)·cot 2ψ

(cot 2φ = 1.5260, cot 2ψ = 0.6973). Then E(K) = ζ·w, and Zalgaller's curve scaled by w is a shortest escape path.

*Proof.*
- The triangle T = PQV lies in K by convexity.
- Its end angles on PQ are α = arctan(w/x) and β = arctan(w/y).
- α ≤ 2φ ⇔ x ≥ w·cot 2φ, and likewise for β.
- α + β ≤ 2ψ ⇔ cot(α + β) = (xy/w² − 1)/((x + y)/w) ≥ cot 2ψ, since α + β < π.
- Since α + β ≤ 2ψ < 90°, the apex angle is obtuse. So PQ is the longest side and T's minimum width is its altitude
  w.
- Theorem A gives E(T) = ζw. Monotonicity gives E(K) ≥ ζw, and K lying in a strip of width w gives E(K) ≤ ζw. □

**Examples.**
- **Symmetric contact** (x = y = c/2): the condition is c ≥ 2w·cot ψ = 3.833w.
- **Thin trapezoids and parallelograms.** Any trapezoid whose two parallel sides are the width lines qualifies when
  the shorter side reaches over a point at distance ≥ 1.526w from both ends of the longer side, and the cot 2ψ
  inequality holds.
- **Rectangles w × ℓ:** the triangle route needs ℓ ≥ 3.833w, but a rectangle needs no triangle: Corollary G′ below
  gives ℓ ≥ √(ζ² − 1)·w = 2.047w, which is sharp for rectangles.
- **Strictly convex shapes** (for example ellipses) are not covered, because K ∩ L₁ is a single point.
- **Thin rhombi** are not covered either: their width lines meet K in sides that are offset along the strip. This is
  consistent with Deng's numerics, in which bent paths beat the strip path for rhombi with angle below 60°.

**Corollary G′ (rectangles).** If K has minimum width w and contains a w × ℓ rectangle with w² + ℓ² ≥ (ζw)², i.e.
ℓ ≥ √(ζ² − 1)·w = 2.0471w, then E(K) = ζw.
*Proof.* By the Jones–Schaer criterion (Univ. of Calgary report, 1970; published implicitly in Schaer–Wetzel, Israel
J. Math. 12 (1972); quoted in Finch–Wetzel 2004, p. 649), an a × b rectangle contains a congruent copy of every path of
length L iff a² + b² ≥ L² and min(a, b) ≥ L/ζ. With a = w, both hold for every L < ζw. So every path shorter than ζw
fits in the rectangle, hence in K, and E(K) ≥ ζw. □
(The weaker case ℓ ≥ ζw has a two-line proof: a path of length L < ζw fits in a strip of width w by Zalgaller's
theorem, and its extent along the strip is at most L. Finch–Wetzel also note that the threshold √(ζ² − 1) is exact
for rectangles, where the diagonal ties with Zalgaller's curve.)

**Proposition N (free arc directions; a sufficient condition for E(K) < ζw).** Let K be a convex polygon of minimum
width w = 1, with outward normal n_b of a side realising the width, and let Z be Zalgaller's curve in its own frame.
For a rotation r write F_c(r) = Σ λ_i h_{Z}(n_i − r) − Σ λ_i h_K(n_i) for each *circuit* c of K's side normals
(an opposite pair, or a positively spanning triple, with Σ λ_i n_i = 0, λ > 0). Z escapes K at r iff max_c F_c(r) ≥ 0.
Call r *free* if max_c F_c(r) > 0. Suppose there is an arc normal t of Z (t in the open B-arc range (φ, 90° − 2ψ) or
A-arc range (90° + 2ψ, 180° − φ)) such that both r = n_b − t and r = n_b + π − t are free. Then E(K) < ζ.
The same holds with Z replaced by its mirror image.

*Proof.*
- Freeness is an open condition, so both orientations are free with margin m > 0 for every t in a closed interval
  J ∋ t of length ε, inside the arc range.
- Replace the arc piece of Z with normals in J by its chord. The new curve Z′ is shorter by ε − 2 sin(ε/2) > 0.
- h_{Z′} = h_Z outside J, because on a circular arc each point supports only its own normal. On J,
  h_Z − (1 − cos(ε/2)) ≤ h_{Z′} ≤ h_Z.
- Take any rotation r. If neither n_b − r nor n_b + π − r lies in J, the width of Z′ across the width lines is that of
  Z, which is ≥ 1. So Z′ escapes the strip of width 1 containing K, hence escapes K.
- Otherwise r = n_b − t′ or r = n_b + π − t′ with t′ ∈ J. Some circuit has F_c(Z, r) ≥ m, and
  F_c(Z′, r) ≥ m − (Σ λ_i)(1 − cos(ε/2)) > 0 once ε is small. So Z′ escapes K at r. □

This generalises the chord cut of Proposition S. On triangles the test reproduces Theorem A's arc boundary: it finds
free arc normals exactly when max(α, β) > 2φ, and none at (30°, 30°), where the loss comes from the corner
mechanism of Proposition C instead (freeness.py).

*Correction of an earlier remark.* An earlier draft of this section said that the trapezoid
(0,0), (4,0), (3.6,1), (3.2,1) has E = ζ (optimiser ratio 1.00013), and so that the sharp criterion is strictly
wider than Corollary G. That was wrong. Z is free at both width orientations for B-arc normals t ∈ (φ, 21.4°), so
Proposition N gives E < ζ. A direct check (trap_skew_cut.py) confirms it: cutting the arc over normals (φ, φ + 4°) still escapes at every
orientation (0.0005° grid, exact support functions) and saves 1.4·10⁻⁵. That is below the optimiser's noise of about
10⁻⁴, which is why the optimiser missed it.

*Trapezoid map (trapezoid_map.py).* Trapezoids (0,0), (b,0), (x₂,1), (x₁,1) of minimum width 1, with
b ∈ {2.5, …, 7}, top length 0–2.2 and the top slid along the base (439 shapes):
- Corollary G or G′ proves E = ζ for 203 of them (39 of these via the rectangle criterion, tops of length 2.2).
- Proposition N proves E < ζ for 94.
- No shape satisfies both, as it must be.
- 142 are undecided: 3 triangles (Proposition C applies, so E < ζ) and 139 genuine trapezoids. Most are of two kinds:
  - some inscribed triangle meets the arc condition max(α, β) ≤ 2φ but none meets the corner condition. This is the
    trapezoid analogue of Proposition C, which is not yet proved for polygons;
  - short shapes (b ≤ 3.5) or tops near one end, where Z is not free but other paths (diagonals, bent paths) may win
    globally.

**No polygon analogue of Proposition C at first order (atom_check.py).** Proposition C needs a circuit that is tight
for Z at the atom orientation (AB on a width line) and whose corner state has |X| > 1. In a triangle that circuit is
the triangle itself. In every one of the undecided genuine trapezoids (top length > 0), the only tight circuit
there is the width strip: the triangle circuit formed by the base and the two legs has F ≤ −0.07, for Z and for its
mirror. For the strip, the corner state is X = (−cos 2ψ, 0), of norm cos 2ψ < 1. So no corner deformation shortens
Z to first order. Together with the arc test (at every arc normal at least one of the two width orientations is not
free), this makes Z a first-order local minimiser for all of these trapezoids. The heuristic step is that first-order
optimality is judged from the tight constraints only.

That does not mean E = ζ there. A trapezoid K_l with a short top of length l over the apex of a triangle T with
E(T) < ζ (for example T(30°, 30°), by Proposition C) lies in the triangle T₁(l) formed by its base and legs. As
l → 0, T₁(l) lies in (1 + ε)·T after a rigid motion, for any ε > 0. Monotonicity and scaling give
E(K_l) ≤ (1 + ε)·E(T) < ζ for small l. So for small tops Z is a local but not a global minimiser, and the shorter
path is a finite deformation (a truncated caliper), not an infinitesimal one.

So the undecided region cannot be settled by first-order arguments. Settling it needs either explicit finite
competitors, verified exactly as in trap_skew_cut.py, or a global lower bound that switches between the strip and
the other circuits. Whether Corollary G is sharp for trapezoids remains open.

A calibration with any family of inscribed height-w triangles (a different triangle per source direction) does not
go beyond Corollary G. Tightness at Z gives the conditions: on the B-arc a triangle with β ≤ t + φ and α ≤ 90° − t at
source normal t (so β ≤ 2φ is needed near t = φ), the mirror on the A-arc, and α + β ≤ 2ψ at the atom; a ledger scan
confirms these are also sufficient for convex paths. For a set of apex positions forming an interval, these hold exactly
when one apex works for all three. Closing the gap therefore needs genuinely disjunctive arguments, which use the
strip at some orientations and other circuits at others.

**Remark U (uniqueness; sketch only, not a theorem here).** The equality analysis of the calibration points to the
scaled Zalgaller curve being the *unique* shortest escape path when α + β < 2ψ and max(α, β) ≤ 2φ.
- Equality forces |R| = 1 on every segment.
- Any migrated prefix or suffix has |R| ≤ 0.679 < 1, so the path must be convex.
- Inside a window block |R| strictly decreases, so each window block sits at a single vertex.
- |X| < 1 forces Z_q and Z_p onto one vertex, C.
- Tightness of the escape inequality on supp ν forces the arcs to be unit circles about the endpoints and C to lie
  at height 1.
- On the boundary α + β = 2ψ we have |X| = 1, which allows a segment between Z_q and Z_p. So uniqueness may fail
  there.

Making this rigorous needs the calibration and the rigidity step for general rectifiable curves (cf. T–D
Remark 4.3), because the minimiser is not polygonal. That has not been done.


## 12. Truncated calipers: explicit competitors past the corner boundary [C, floating point]

**Family (truncated.py).** Symmetric curves of width 1 with two parameters (a, e):
A = (a, 0) → tangent segment → unit arc about B = 0 → tangent segment → C₁ = (a/2 + e, c_y) → C₂ = (a/2 − e, c_y) →
the mirror image back to B. The height c_y is fixed by the atom constraint of the triangle used there:
c_y + e·tan g = H, where g is that triangle's base angle and H its height. Zalgaller's curve is a = sec φ, e = 0.
Everything is exact (segments and circular arcs); only the escape check is numerical.

**Certificate.** After optimising (a, e), the curve is scaled by σ = 1 + 4·10⁻⁶. Escape is checked on
4·10⁶ rotations against every circuit of K, with exact support functions. The check needs a margin above the grid
error (Σλ)·σR·π/M, using that a support function of a set within distance R of B is R-Lipschitz in the angle. This
is a floating-point certificate. An interval-arithmetic version, as in corner_slack_iv.py, would make it rigorous.

**Isosceles triangles T(g, g), height 1** (corner boundary at g = ψ = 27.555°; results/logs/truncated_isosceles.log):

| g | certified length | 1 − L/ζ |
|---|---|---|
| 28.0° | 2.2781606 | 5.8·10⁻⁵ |
| 28.5° | 2.2776619 | 2.8·10⁻⁴ |
| 29.0° | 2.2767919 | 6.6·10⁻⁴ |
| 30.0° | 2.2738969 | 1.9·10⁻³ |
| 31.0° | 2.2693952 | 3.9·10⁻³ |
| 33.0° | 2.2552642 | 1.0·10⁻² |

These are upper bounds for E(T). They give explicit numbers for Proposition C, and match Gibbs's "truncated
caliper" phase (about 28°–30.8°). Above 30.8° Gibbs reports a different phase, so the true values there may be
lower still.

**Symmetric trapezoids near these triangles (trapezoid_competitors.py, results/logs/trapezoid_competitors.log).**
Base b, centred top of length l. The curve has to escape the triangle T₁ formed by the base and the legs at the
atom, and T₁ has height H₁ > 1, so the family is used with g = leg angle and H = H₁.
- A certified gain appears only for very short tops: l = 0.02 at b = 3.3 (gain 7·10⁻⁵) and at b = 3.1 (4.9·10⁻³).
- For l ≥ 0.05 at b ≤ 3.6, and for every l > 0 at b ≥ 3.4, the best curve in the family is longer than ζ. The penalty
  is roughly (H₁ − 1)·ζ, and H₁ − 1 grows like 0.28·l, which soon outweighs the truncation gain of 10⁻⁴ to 10⁻².

**What this says about the undecided trapezoids of §11.** The rigorous continuity argument (E(K_l) < ζ for small l)
is real but reaches only a sliver: tops of length a few hundredths. For the undecided trapezoids in the map
(top length ≥ 0.3), Zalgaller's curve is a first-order local minimiser (§11), and this family finds nothing shorter.
That is evidence, not proof, for

**Conjecture T.** For most of the undecided trapezoids, in particular those with a top of length ≥ 0.3 centred over
a base of length ≥ 3.5, E = ζ. If so, Corollary G is far from sharp for trapezoids, and the true criterion is a
genuinely disjunctive one, using the strip at some orientations and the leg triangle at others.

The family is restrictive (symmetric, with tangent segments and unit arcs), so a richer family could still find
gains. The natural next steps are an asymmetric family for off-centre tops, and a certified lower-bound search
(branch over orientations and circuits) for one or two undecided trapezoids.

**A first attempt at a lower bound: the disjunctive calibration (disjunctive_ledger.py; convex paths only).**
For a trapezoid K = S ∩ T₁ (width strip S, leg triangle T₁ of height H₁), escape at each rotation means escaping S or
T₁. Take the strip measure ν. At each source direction t, an escaping path either has width ≥ 1 across t, so the
strip inequality holds, or it fits in S at both rotations that put t on a width line. Then it escapes T₁ at both,
and the T₁ inequality divided by H₁ holds, with the same right-hand side 1. Integrating against ν again gives total
ζ, whichever option the path takes at each t. The lower bound len ≥ ζ follows if the angular ledger stays in the unit
disc for every switching set. The worst case over switching sets is computed exactly, position by position, as
max over e of Σ_s max(option values).
- If the path has width ≥ 1 across the atom direction (the gap normal), the ledger stays in the unit disc for every
  switching pattern on the arcs, in all four trapezoids tested (b = 3.5, l = 0.3 and 0.8; b = 3.0, l = 0.8;
  b = 3.9, l = 0.8). So for convex paths of this kind the bound ζ holds, numerically.
- If the atom switches to T₁, the best choice found (which T₁ rotation to use, and how to split the gap atom) still
  reaches |R| = 1.041 for b = 3.5 and 1.119 for b = 3.0, l = 0.8. It stays below 1 only for b = 3.9, l = 0.8, a shape
  Corollary G already covers.

So the disjunctive calibration proves nothing new yet. What remains is convex paths whose height over their own chord
is below w. They escape the leg triangle at both atom rotations. The §12 competitors suggest such paths cost about
(H₁ − 1)·ζ extra, but this calibration does not capture that. A separate argument for this class, for example a
calibration that does not use the strip measure, is the missing piece, together with the non-convex (rigidity) part.

## 13. Progress on Conjecture T (convex paths) [A + N]

Setting: a trapezoid K of minimum width 1 whose width lines carry the base (length b) and the top (length l), with
leg triangle T₁ (base angles α₁, β₁, height H₁; b = cot α₁ + cot β₁ + l). Split the convex escape paths by their
height over their own chord FT (equivalently, their width across the gap normal).

**Lemma L (low paths; elementary).** A convex escape path of height < 1 over its chord has length ≥ 2 + l.
*Proof.* Put the chord on the x-axis with the path above it. At the rotation that puts the chord on the base line the
path fits in the width strip, so it must escape T₁ there:
p·h(90° + α₁) + q·h(90° − β₁) ≥ H₁ (h(−90°) = 0). Let L and R be points of the path attaining these two support
values. With κ = p sin α₁ = q sin β₁ = sin α₁ sin β₁ / sin(α₁ + β₁) and p cos α₁ + q cos β₁ = 1, this reads
κ(x_R − x_L) ≥ H₁ − p cos α₁·y_L − q cos β₁·y_R. The path runs from F through L and R (in some order) to T, with F and T
on the x-axis, so its length is at least y_L + |LR| + y_R ≥ y_L + y_R + (x_R − x_L)
≥ (1 − cot α₁)·y_L + (1 − cot β₁)·y_R + H₁/κ. When α₁, β₁ < 45° both coefficients are negative, so with y ≤ 1 the
minimum is at y_L = y_R = 1, giving 2 − cot α₁ − cot β₁ + H₁(cot α₁ + cot β₁) = 2 + b − cot α₁ − cot β₁ = 2 + l. □
(The branch-and-bound relaxation in scripts/polygons/low_chord_bound.py returns exactly 2 + l on four trapezoids.)
So low paths are no threat once **l > ζ − 2 = 0.2783**, which matches the empirical threshold of Conjecture T. For a
leg angle ≥ 45° the minimum on that side is at y = 0 instead; in general the bound is
b + min(0, 1 − cot α₁) + min(0, 1 − cot β₁), which is ≥ 2.3 > ζ on all 27 trapezoids listed below.

**Non-low paths: the disjunctive calibration (scripts/polygons/disjunctive_map.py, results/logs/disjunctive_map.log).**
If the path has width ≥ 1 across the gap normal, the atom stays on the strip and only the arc sources can switch to
the leg triangle. Worst ledger state over all switching sets, minimised over one global choice of T₁ rotation and the
mirror frame, on all 139 undecided genuine trapezoids:
- ≤ 1 (to grid accuracy, 1 + 5·10⁻⁴) for 27 of them, mostly tops near the centre, for b from 2.5 to 7;
- above 1 for the other 112 (worst 1.126, right-angled trapezoids). The optimiser finds nothing below ζ for the ones
  tried (ratios 1.0002, 1.0012 and 1.0052), so the calibration rather than the claim seems to fail there; a policy
  that chooses the T₁ rotation per source, after the switching set is known, may do better.

**Status.** For the 27 trapezoids above, every convex escape path has length ≥ ζ, with the non-low part still
numerical. Remaining for a proof of Conjecture T on them: (1) a rigorous version of the non-low ledger bound, in the
block style of §4; (2) the non-convex case, i.e. a rigidity argument for K in place of T (Λ-gap, placements and a
five-point exclusion with the disjunctive escape condition); (3) extending the ledger to off-centre tops.

**Step (1) of the status list: towards a rigorous non-low ledger bound (scripts/polygons/lemma_d_check.py,
results/logs/lemma_d_check.log).**

*Structure.* For the strip-only family the ledger state lies exactly on the unit circle for every walk position from
−16.6° to 196.6° (it is the unit tangent of Zalgaller's curve), and strictly inside elsewhere. So the bound has to be
proved with zero slack on that range; a plain grid-plus-Lipschitz certificate cannot do it.

**Lemma D (rigorous).** Let |R| = ρ ≤ 1 and let δ_s be the changes caused by switching the sources s, with sizes
n_s = |δ_s| and inward cosines c_s = −R·δ_s/(ρ n_s). Put N(μ) = Σ_{c_s ≤ μ} n_s. If for every λ
  Φ(λ) := N(λ)² − 2ρ Σ_{c_s ≤ λ} c_s n_s ≤ 1 − ρ²,
then |R + Σ_{s∈W} δ_s| ≤ 1 for every switching set W. A sufficient pointwise form is N(μ) ≤ ρμ for all μ.
*Proof.* |R + Δ|² ≤ ρ² − 2ρ Σ_W c_s n_s + (Σ_W n_s)², by |Δ| ≤ Σ_W n_s. For a fixed value of Σ_W n_s the right side is
largest when W takes the sources of smallest c first, so its maximum over W is ρ² + max_λ Φ(λ). Finally
Φ(λ) = 2∫₀^λ (N(μ) − ρμ) dN(μ), which is ≤ 0 if N(μ) ≤ ρμ. □

*Near tangency.* A switched source t pulls the state inward by m(1 − 1/H₁)·sin(θ − t) just after the position θ
passes t, so for small μ these sources give N(μ) = (1 − 1/H₁)·arcsin(μ) ≤ μ: the condition holds at the tangency
for every trapezoid, because 1/H₁ > 0.

*Numerical check.* With the policy and mirror frame chosen per trapezoid, Lemma D's condition holds on **19 of the
27** trapezoids: on the unit-circle range every switch points inward and sup N(μ)/μ ≤ 0.71 for μ ≥ 0.002 (≤ 0.49
for the base-3.5 ones), and Φ ≤ 1 − ρ² elsewhere. The other 8 pass the exact worst-case computation but not Lemma D,
whose triangle inequality loses too much there.

**Step (1b): the certificate (scripts/polygons/lemma_d_cert.py, results/logs/lemma_d_cert.log).** For the 19
trapezoids the non-low ledger bound |R(θ) + Σ_{s∈W} δ_s(θ)| ≤ 1 (all walk positions θ, all switching sets W of arc
sources) is now proved by interval arithmetic (python-flint arb, 100 bits; 34 s for all 19). The walk is split into
zones by the strip events (rel coordinates):

- *Circle zone* [π/2 − φ, 3π/2 + φ]. Here R(θ) = u(ω(θ)) exactly: ω = φ + π/2 on [π/2 − φ, π/2 + φ], ω = θ on
  [π/2 + φ, π − 2ψ] and [π + 2ψ, 3π/2 − φ], ω = π − 2ψ on [π − 2ψ, π), ω = π + 2ψ on (π, π + 2ψ], ω = 3π/2 − φ on
  [3π/2 − φ, 3π/2 + φ]. *Proof.* On (π − 2ψ, π) the remaining strip mass is arc 1's antipodes, arc 2 and the atom's
  antipode, which sum to (2 sin φ − 2 cos 2ψ, sin 2ψ); this is u(π − 2ψ) because **2 sin φ = cos 2ψ**, which with
  tan ψ = 1/(2 cos φ) is equivalent to Zalgaller's cubic 8s³ − 4s² − 10s + 3 = 0 for s = sin φ. The other pieces
  follow by adding or removing ∫u over the arc passed (for example R = u(π − 2ψ) + ∫_{t*}^{π/2−2ψ} u(t) dt = u(t* + π/2)
  on the arc-1 zone) and the atom MU·u(π/2). □ So ρ = 1, and Lemma D's pointwise form N(μ) ≤ μ is checked with cell
  bounds. Sources within η = 0.05 of the tangency point t* (t* = θ − π/2, or the fixed arc end) are bounded in closed
  form: their pattern is "only the shared direction t has passed" (or "only t remains"), δ = ±κ u(t) with
  κ = 1 − 1/H₁ = l/b, and c = sin|t − t*| exactly, so N_win(μ) ≤ κ·min(arcsin μ, η). All other switches have
  c ≥ c̲ > 0 on their cell, and N_win(c̲_k) + Σ_{i≤k} ν̄_i ≤ c̲_k at every cell bound c̲_k, which suffices because
  μ − κ arcsin μ is increasing (cos η > κ).
- *Off zones* [0, 2ψ] and [2π − 2ψ, 2π] (|R| = MU/2 = 0.820): the prefix form of Lemma D,
  ρ² + X_j² − 2ρL_j ≤ 1 at every prefix j of the cells sorted by c̲ (X_j = Σν̄, L_j = Σ c̲ν̄; exact for the
  fractional relaxation, whose maximum is at a prefix), at both ends of the ρ-ball.
- *Transition zones* [2ψ, π/2 − φ] and [3π/2 + φ, 2π − 2ψ], where |R| rises to 1 and both sides of Lemma D's
  inequality tend to 0. **Lemma P.** Let θ_e = π/2 − φ and θ = θ_e − Δ. If at θ_e every switch points inward with
  N_e(μ) ≤ γμ (γ < 1), and in (θ, θ_e] only the strip antipodes of arc 2 change status (checked by intervals for the
  other seven direction families), then for every W, R(θ) + Σ_W δ_s(θ) = V_W + e with V_W = R_e + Σ_W δ_s(θ_e) and
  e = ∫_{D∖W} u(t + π) dt, D = (t_θ, t_e]. Lemma D's computation at θ_e gives |V_W|² ≤ 1 − (1/γ − 1)S² with
  S = Σ_W |δ_s(θ_e)|; also R_e·e ≤ −k|D∖W| with k = min_D(−R_e·u(t + π)), |e| ≤ |D∖W| and |V_W − R_e| ≤ S. Hence
  |V_W + e|² ≤ 1 + Δ'²/(1 − γ) − 2kΔ' ≤ 1 whenever Δ' = |D∖W| ≤ 2k(1 − γ). □ (The other zone is the mirror case, with
  arc 1's antipodes.) With γ from the certified circle cell at θ_e (0.47–0.71), Lemma P covers the whole zone for 18
  trapezoids and 0.309 of its 0.319 rad for b = 2.5, l = 0.8; the rest of that zone, where |R| ≤ 0.82 + 0.01, passes
  the prefix form on cells. The margin of Lemma P is 0.004 for b = 2.5 and 0.10–0.26 for the others.

*One frame per trapezoid suffices.* The certificate uses one T₁ frame per trapezoid (the mirror flag in the log).
This covers every convex escape path: time reversal makes any convex path traverse its hull counterclockwise, which
is the case the ledger of §4 treats, for K itself (mirror = False). Alternatively, the reflection σ followed, if
needed, by time reversal gives a counterclockwise path for σK (mirror = True). Both preserve length and the height
over the chord.

Status patterns of a source cell that are ambiguous on a position cell are all counted (over-counting is safe).
Source cells are clipped to the tangency windows conservatively, and each window is widened by 10⁻²⁵ on both sides,
so slivers created by ties lie inside the window's closed-form bound (length η + 2·10⁻²⁵).
Differences below 10⁻²⁵ between a direction's rel value and a cell end are treated as ties: they come from equal
closed-form numbers (zone ends are rel values of arc ends, and cell ends are commensurate). In any case a misjudged
tie would affect only positions within 10⁻²⁵ of a cell end, and the worst-case state depends continuously on θ.
*Checks:* the identity R = u(ω(θ)) is confirmed numerically (to 10⁻²⁰) at every circle cell's ends and midpoint;
negative controls (b = 3, l = 0.8, x₁ = 0.7333 and b = 2.5, l = 0.8, x₁ = 0.7083, where Lemma D's condition fails
numerically) are rejected.

**Consequence.** For these 19 trapezoids (listed in the log; b from 2.5 to 3.9, tops 0.3 to 1.5) every convex escape
path has length ≥ ζ: low paths by Lemma L, the others by the certified disjunctive calibration. What remains for
Conjecture T on them is step (2), the non-convex case: a rigidity argument for K in place of T (Λ-gap, placements
and a five-point exclusion with the disjunctive escape condition).

**Step (2), first findings: the non-convex case needs a new calibration (scripts/polygons/nonconvex_scan.py,
scripts/polygons/nonconvex_calibration.py; logs in results/logs/).**
- *Why Theorem A's route does not transfer directly.* A non-convex shortest path has a Λ-gap of height h < 0.944 < 1
  (two-gap estimate), so across the gap normal it fits in the strip and must escape the leg triangle there. The gap
  atom therefore has to use the T₁ option. That is the "atom switched" case in which the strip-measure calibration
  already fails for convex paths (§12, |R| up to 1.04 for b = 3.5); for convex paths it was bypassed by the elementary
  Lemma L, which has no non-convex analogue with enough strength (a crude version gives about 1.86 < ζ for b = 3.5).
- *Numerics.* Random multistart (90 runs on each of four certified trapezoids) finds no non-convex escape path
  shorter than ζ. The shortest non-convex local optima are 1.055ζ (b = 2.5, l = 0.8; an S-shape), 1.130ζ
  (b = 3.0, l = 0.3), 1.188ζ (b = 3.5, l = 0.3; a Z-shape) and 1.351ζ (b = 3.9, l = 0.8). So Conjecture T is not
  contradicted. (The "1.0124" entries in the log are convex V-shapes misclassified by the convexity test.)
- *The strip measure cannot certify them.* For each path the per-source option (strip, or T₁ at either base
  orientation, or any mixture of the feasible ones) was optimised by SOCP to minimise the ledger maximum, with the
  measure's atom on each hull-gap normal. The best values are 1.062 (b = 2.5), 1.071 (b = 3.0) and 1.015 (b = 3.5),
  all above 1 although these paths are 5–19% longer than ζ; only the b = 3.9 paths are certified (0.89). Letting
  the measure rotate freely does not help (best 1.18 for the S-shape).
- *Consequence.* Step (2) needs a different dual measure for paths with a low gap, or a direct computer-assisted
  lower bound for non-convex paths (a larger analogue of the five-point exclusion, exploiting the 5–35% margins).
  Both are open.

**Step (2), route 2: a direct lower bound for non-convex paths (scripts/polygons/nonconvex_cert.py,
results/logs/nonconvex_cert.log).** The strip measure is not needed: a short witness-point argument suffices.

*Lemma NC.* Let K be one of the 19 trapezoids and γ a non-convex standard escape path with len γ < ζ. By Lemmas A.5,
A.6′ and A.7 (which use only that the escape class is monotone under hull inclusion), γ has a Λ-gap FT with an
opposite hull vertex M (on the support line parallel to FT), F ≺ M ≺ T, and height h ≤ len/(1+√2) < ζ/(1+√2) < 1.
Put F = (0, 0), T on the positive x-axis (time reversal) and the hull in 0 ≤ y ≤ h.
- With FT on the base line, γ lies in the open strip, so it must escape T₁ there. (If it fitted in int T₁ it could be
  slid down inside T₁, whose horizontal sections [x₁y, b − x_r y] grow by inclusion downwards because x₁, x_r > 0,
  i.e. both base angles are acute, until it lies in int S ∩ int T₁ = int K.) The
  escape criterion of T₁ at that rotation, multiplied by b − l and using cot a₁ = x₁, cot b₁ = x_r = b − x₁ − l,
  κ = 1/(b − l) and H₁ = b/(b − l), gives hull vertices L, R with (x_R − x_L) + x₁y_L + x_r y_R ≥ b.
- With FT on the top line (rotation by 180°) the same argument gives hull vertices L′, R′ with
  (b − l)h + (x_R′ − x_L′) − x₁y_R′ − x_r y_L′ ≥ b.
- γ visits F, M, T, L, R, L′, R′ (hull vertices, each once) in some order with F ≺ M ≺ T, so len γ is at least the
  length of the chain through these points in that order, and at least (1+√2)h.

*Certificate.* For each of the 840 orders, max(chain, (1+√2)h) > ζ over all configurations satisfying the linear
constraints above (y_F = y_T = 0, y_M = h, 0 ≤ y ≤ h, x_T ≥ 0, h ≤ ζ/(1+√2), and the two inequalities). The proof
of each case is an LP/SOCP duality certificate: λ ∈ [0, 1], rational w_i with |w_i| ≤ λ (so λ·chain ≥ Σ w_i·ΔP_i),
and rational multipliers y ≥ 0. It is checked in exact rational arithmetic, with outward rational bounds for ζ,
ζ/(1+√2) and 1+√2. Rounding residuals ρ are absorbed by |ρ·v| ≤ |ρ|₁ζ, which is valid because if the chain is
shorter than ζ every point lies within ζ of F. **All 19 trapezoids pass, all 840 orders each** (40 s). The worst
bound is 2.3394 (b = 3, l = 0.3); the others are 2.3676 to 3.3204.
*Checks:*
- The relaxation is tight for the shortest non-convex path found for b = 2.5, l = 0.8. That S-shape (length 2.4029)
  fails to escape by 0.1%; scaled up just enough to escape, it has length 2.4054, against the bound 2.4053.
- A negative control (b = 3.5, l = 0.05) fails on 24 orders (worst 2.187 < ζ).

**Theorem T (19 trapezoids).** For each of the 19 trapezoids listed in results/logs/nonconvex_cert.log, the shortest
escape path has length exactly ζw, and the scaled Zalgaller curve is a shortest escape path. *Proof.*
- *Upper bound:* K lies in its width strip.
- *Lower bound:* a shorter path gives a standard polygonal escape path of length < ζ (reduction, T–D Prop. A.1). A
  one-segment path is a low convex path of height 0 (and in any case diam K ≥ b ≥ 2.5 > ζ). If it is convex:
  - when it is low over its chord, Lemma L gives length ≥ 2.3 > ζ;
  - otherwise the certified disjunctive ledger (step (1b), Lemmas D and P) gives length ≥ ζ.
  If it is non-convex, Lemma NC gives length > ζ. □
*Rests on:*
- the disjunctive calibration set-up of §13 and the ledger framework of §4 (convex paths, Abel summation);
- the imported general lemmas (T–D Prop. A.1 and Lemmas A.5, A.7, and Lemma A.6′), applied to the escape class of K;
- the two computer certificates.

**Round-3 review (REVIEW_NOTES_3.md).** An independent review of §12 (last part) and §13 found no errors that
affect Theorem T. It re-derived G1 and G2, Lemmas L, D, P and NC and the assembly, and re-ran both certificates,
reproducing the logs. Changes made in response:
- the mirror-frame and acute-angle sentences above;
- the one-segment case;
- in lemma_d_cert.py: a 100-bit wrap test in rel(), conservative clipping with windows widened by 10⁻²⁵, float lower
  bounds in kmin, and a guard that ρ > 0 in the prefix form. The log was refreshed with identical margins, and the
  negative control is still rejected.

**Lean.** The finite part of Lemma NC is formalised: `lean/LeanCert/NCMain.lean`, theorem `nonconvex_exclusion_zeta`.
For each of the 19 trapezoids, each of the 840 admissible orders and every configuration satisfying the constraints
with h ≤ ζ/(1+√2), it proves max(chain, (1+√2)h) > ζ, with ζ from the defining properties of φ and ψ. The soundness
argument is proved in Lean. The 15 960 certificates (exact, residual-free; target 2.29 > ζ, height cap 0.95,
r = 2.414 ≤ 1+√2; worst bound 2.3327) are checked by `native_decide`. A negative control (target 2.34) is rejected.
Not formalised: the derivation of the configuration from a path (Lemma NC's geometric part), and the convex case
(Lemmas L, D, P and the interval certificate).

Corollary G does not cover these trapezoids (they were "undecided" in the trapezoid map), so these are new exact
values. The 19 parameter sets are 13 congruence classes: 7 symmetric trapezoids and 6 mirror pairs.

**Theorem T′ (isosceles trapezoids, a two-parameter family).** Every isosceles trapezoid of minimum width 1 with
base 3 ≤ b ≤ 3.9 and top 0.3 ≤ l ≤ b − 1.6 (top centred, so x₁ = x_r = (b − l)/2 ≥ 0.8) has E(K) = ζ. Together with
Corollary G, which covers every isosceles trapezoid with b ≥ 3.833 (the triangle from the base to the midpoint of the
top is admissible there), **every isosceles trapezoid with b ≥ 3, 0.3 ≤ l ≤ b − 1.6 has E = ζ.**

*Proof.* The argument of Theorem T, with both certificates run over boxes of parameters.
- *Elementary parts.*
  - The minimum width is 1, since the width across a leg is b/√(1 + x₁²) > 1.
  - Lemma L gives length ≥ 2 + l ≥ 2.3 when x₁ ≥ 1, and ≥ b ≥ 3 otherwise.
  - Both base angles are acute, and h < 1, so the disjunctive condition and Lemma NC's placements apply.
- *Non-convex paths (scripts/polygons/region_nc_cert.py, results/logs/region_nc_cert.log).* On a box
  [b₀, b₁] × [l₀, l₁], since y ≥ 0 and h ≥ 0, G1 and G2 of every trapezoid in the box imply
  G1′: (x_R − x_L) + x₁^max y_L + x_r^max y_R ≥ b₀ and G2′: (b − l)^max h + (x_R′ − x_L′) − x₁^min y_R′ − x_r^min y_L′ ≥ b₀.
  These have rational coefficients, so one exact certificate per order (the method of Lemma NC) covers the box.
  162 boxes, adaptively split from 0.1 down to 0.0125, all 840 orders each: worst bound 2.2788 > ζ (6 min).
- *Convex paths (scripts/polygons/region_d_cert.py, results/logs/region_d_cert.log).* lemma_d_cert.py run with the
  parameters as arb balls (b, l, and x₁ = x_r, treated as independent balls; b − l passed directly). To keep boxes
  tight, the leg-triangle weights are written without cancellation:
  - 1/H₁ = (b − l)/b, p₁/H₁ = √(1+x₁²)/b, q₁/H₁ = √(1+x_r²)/b and κ = l/b;
  - each δ is computed as the shorter of Σ_remaining and −Σ_passed. These are equal for every true parameter, by the
    balance identities.
  These rewrites leave the 19-point log unchanged. Result: 201 boxes (h = 0.01, K = 60), with Lemma P and its
  fallback cells per box (1 min).
- *Negative controls (all rejected):* convex boxes at b = 2.4, l = 1.5 and b = 3, l = 1.8 (c ≥ −1.24); a non-convex
  box at b = 2.4, l = 0.3 (bound 2.263 < ζ).

Floating-point maps suggest the method also works for some b in [2.6, 3), with tops near 0.5 to 1.1; this is not
certified. The asymmetric (three-parameter) family is Theorem T″ below. Lean versions of the box certificates are not
done (they would export the exact non-convex certificates as for Theorem T).

**Round-5 review (REVIEW_NOTES_5.md, Gemini 4 Neon):** R1–R5 all ✔, no errors; both box certificates, the 19-point
certificate and the three negative controls were re-run and match the logs. Findings recorded here:
- The worst non-convex bound, 2.2788 (margin 5.2·10⁻⁴), is on the unsplit box [3.6, 3.7] × [0.3, 0.4] (order
  F, L′, L, M, R, R′, T). Splitting it once gives at least 2.326, so the small margin is relaxation slack of a coarse
  box, not tightness.
- The float endpoints in lemma_d_cert.py (`lo`, `up` and one float product) are now rounded outward with
  `math.nextafter`; the 19-point and the 201-box certificates give identical results.
- For b ≥ 3.833, Corollary G covers every top length 0 ≤ l ≤ b (the base with the top midpoint is admissible), not
  only 0.3 ≤ l ≤ b − 1.6.

**Theorem T″ (non-isosceles trapezoids, a three-parameter family) [C; not yet independently reviewed].** Let K be a
trapezoid of minimum width 1 with base b, top length l and leg runs x₁, x_r (x₁ + l + x_r = b), labelled so that
x₁ ≥ x_r. If

  3 ≤ b ≤ 3.8,  l ≥ 0.3,  x_r ≥ 0.8,  l + x_r ≥ 1.7,

then E(K) = ζ, and Zalgaller's curve is a shortest escape path. (x₁ < x_r is the mirror image.)

*Proof.* The proof of Theorem T, with both certificates run over 3-D boxes in (b, l, u), u = x₁ − (b − l)/2 ≥ 0, so
x₁ = (b − l)/2 + u and x_r = (b − l)/2 − u (scripts/polygons/asym_cert.py, mode `cert`; results/logs/asym_cert.log).
Per box, all exact or in ball arithmetic:
- *Elementary parts:* x₁, x_r > 0 (acute base angles); b₀² > 1 + max(x₁, x_r)² (minimum width 1); Lemma L's bound
  b + min(0, 1 − x₁) + min(0, 1 − x_r) > ζ, evaluated branchwise as min(b, (b + l)/2 + 1 ∓ u, 2 + l) so that the
  relation x₁ + x_r = b − l is kept.
- *Non-convex paths:* Lemma NC with box-extreme rational coefficients (G1′ uses x₁^max, x_r^max; G2′ uses (b − l)^max,
  x₁^min, x_r^min), all 840 orders.
- *Convex paths:* lemma_d_cert.py with b, l, x₁, x_r and b − l as independent arb balls, in either frame (one frame
  per trapezoid suffices, §13 round-3 note).
Result: 2031 boxes (initial 0.1 × 0.1 × 0.05, split adaptively down to 0.0125), no failures; worst non-convex bound
2.2800 > ζ = 2.27829 (on the box [3.20, 3.25] × [0.30, 0.35] × [0, 0.025], order F, L′, L, M, R, R′, T; splitting
it once gives ≥ 2.3153, so the small margin is relaxation slack — round-6 review); 89 min. Coverage: the initial grid covers the region, and a box is discarded only if no point of it
satisfies the four inequalities (the test checks each inequality at the box's most favourable corner). □

*Scope.* The region is chosen from a coarse map (results/logs/asym_map.log, asym_remap.log): with x₁ ≥ x_r, the convex
ledger fails first, along x_r ≈ 0.75 and along a second edge in the (b, l, u) map; the non-convex certificate never
binds. A control box just past x_r = 0.8 fails (ledger, cell G1); a box just past l + x_r = 1.7 still passes, so that
edge is conservative and the true reach of the method is somewhat larger. For x₁ = x_r the conditions are those of
Theorem T′ except near b = 3, l = 0.3 and for 3.8 < b ≤ 3.9 (T′ covers both; Corollary G covers b ≥ 3.833).


## 14. Past the corner boundary: the truncated caliper and its candidate calibration [N]

Isosceles triangles T(g, g) of height 1 with g slightly above ψ = 27.555° (scripts/exploration/truncated_*.py,
results/logs/truncated_closed_form.log).

**Step 1 (the optimum).** The 2-parameter truncated caliper of §12 is a local optimum. The 5-parameter family does
not improve it, and an unconstrained polyline optimisation started from it stays about 3·10⁻⁴ above it, consistent
with discretising the arcs. Its parameters have closed forms, which match to 7 digits for g = 28.5°–30.5°:
- the arc about B has normals [t₁, 90° − 2g], with **2 sin t₁ = cos 2g**;
- A = (sec t₁, 0), so A–T₁ is tangent;
- the corner C is cut by a horizontal segment C₁C₂;
- **L(g) = π − 4g − 2 arcsin(½ cos 2g) + 2 sin 2g.**

At g = ψ this equals ζ exactly, by (I1) and (I2). This is Zalgaller's curve with ψ replaced by g at the corner, and
φ replaced by t₁(g) at the ends.

**Step 2 (the dual measure).** At a converged polyline the escape SOCP has strong duality, with the trust region
slack (multipliers about 10⁻⁸). Its multipliers, normalised by the base weight of the circuit, are the measure
  ν_g = unit density on [t₁, 90° − 2g] ∪ [90° + 2g, 180° − t₁] + an atom 2 sin 2g at the gap normal,
i.e. Zalgaller's measure with ψ → g and φ → t₁. Two checks:
- The atom is 1.7321 = 2 sin 60° at g = 30° and 1.6775 against 2 sin 57° = 1.6773 at g = 28.5°.
- The total mass 2(π/2 − 2g − t₁) + 2 sin 2g is exactly L(g).

**Why the corner works.** Before the corner the ledger state is the arc's end tangent d₁ = (−cos 2g, sin 2g). The leg
atom q·μ·u(90° − g), with q = 1/(2 cos g) and μ = 2 sin 2g, has size 2 sin g. Removing it gives
X = (−cos 2g − 2 sin²g, sin 2g − 2 sin g cos g) = (−1, 0) exactly. So X is the unit tangent of the cut C₁ → C₂, and
the other leg atom at C₂ brings the state to (−cos 2g, −sin 2g). This is the mechanism of Proposition C at its optimum:
past 2ψ the corner atoms can no longer share one vertex, and the cut makes the intermediate state a unit vector.

**Step 3 (convex paths, numerical; scripts/exploration/truncated_ledger.py, truncated_scalene.py,
results/logs/truncated_scalene.log).** Write s = α + β ≥ 2ψ and let t₁(s) be given by 2 sin t₁ = cos s. The measure
depends on s alone: ν_s = unit density on [t₁, 90° − s] ∪ [90° + s, 180° − t₁] plus an atom 2 sin s at the gap
normal, total base mass
  L(s) = π − 2s − 2 arcsin(½ cos s) + 2 sin s   (L(2ψ) = ζ; L decreasing in s).
- **Scalene corner identity (exact).** With leg weights p = sin β / sin s, q = sin α / sin s, the state after the first
  corner atom is X = (−cos s, sin s) − 2 sin α (sin β, cos β) = (−cos(α − β), sin(β − α)) = u(180° + α − β), a unit
  vector, for every split of s. So the corner always lands on the circle, and the cut is tilted by α − β.
- **Ledger.** For convex CCW paths with the atom on the gap normal, min over the atom split of max |R| is 1 (to 10⁻⁹)
  whenever **max(α, β) ≤ 2 t₁(α + β)** and exceeds 1 just outside (e.g. 1.000012–1.000018 at 0.3° outside, for
  s = 56°–59.2°). This is the block-separation condition: it is Theorem A's max(α, β) ≤ 2φ with φ → t₁(s), and for
  isosceles triangles it is g ≤ g* = 29.6246°.
- **Upper bound.** The tilted truncated caliper (the same arcs and tangent segments as the isosceles caliper for s,
  cut in direction u(α − β), offset found by a 1-D search) escapes with length L(s)(1 + 2·10⁻⁸) at every grid point,
  isosceles and scalene, inside the region (the residual is the polyline discretisation).

**Conjecture P (phase 2; proved as Theorem P in §15).** If 2ψ ≤ α + β and max(α, β) ≤ 2 t₁(α + β), then
E(T(α, β)) = L(α + β)·w, attained by the tilted truncated caliper. At α + β = 2ψ this is exactly Theorem A's boundary, so Theorem A and Conjecture P together
describe one region: max(α, β) ≤ 2 t₁(max(α + β, 2ψ)), with E = L(max(α + β, 2ψ))·w. The region ends at the
isosceles point g* = 29.62°. Gibbs reports the isosceles phase continuing to about 30.8°, so between 29.6° and 30.8°
the optimum is presumably still a truncated caliper but certified by a different measure (an analogue of the arc
boundary of Theorem A, where the endpoint arcs change).

**What a proof needs.** (i) Make the ledger rigorous: the block-by-block argument of Lemma 5.1 with φ → t₁(s) and the
corner identity above (the end blocks are the same computation with different constants; the corner is now exact).
(ii) Non-convex paths: the rigidity argument of §6 with ζ replaced by L(s) < ζ. The two-gap bound
L(s)/(1 + √2) ≈ 0.943 is still below 1, and a five-point exclusion over the two-parameter region is the same kind of
certificate as before. Neither step looks new in kind; both are work.

## 15. Proof of Conjecture P (phase 2): Theorem P [A + C; reviewed in round 4]

**Theorem P.** Let T = T(α, β) have minimum width w (the height to its longest side), and put s = α + β. If
2ψ ≤ s and max(α, β) ≤ 2 t₁(s), where 2 sin t₁(s) = cos s, then

  E(T) = L(s)·w,  L(s) = π − 2s − 2 t₁(s) + 2 sin s,

and the tilted truncated caliper Γ_{α,β} below is a shortest escape path. (The region forces s ≤ 2g* = 59.2491°.)
Together with Theorem A: on R = {max(α, β) ≤ 2 t₁(max(s, 2ψ))}, E(T) = L(max(s, 2ψ))·w. At s = 2ψ, t₁ = φ and
L = ζ, so the two statements agree on their common edge.

Throughout, w = 1 and coordinates are B = 0, A = (a, 0), a = sec t₁.

### 15.1 The curve and its length [A]
Γ = Γ_{α,β}: A → T₁ = u(t₁) (tangent) → unit arc about B over normals [t₁, 90° − s] → T₂ = u(90° − s) → C₁ → C₂ →
T₂′ = A + u(90° + s) → unit arc about A over normals [90° + s, 180° − t₁] → T₁′ → B. The three lines through the
corner are
- ℓ₁: u(90° − s)·x = 1 (tangent at T₂), ℓ₂: u(90° + s)·(x − A) = 1 (tangent at T₂′),
- the cut ℓ_c: u(90° + d)·x = k, with d = α − β and **1 + k = cos α (2 cos β + a sin β)**,
and C₁ = ℓ₁ ∩ ℓ_c, C₂ = ℓ₂ ∩ ℓ_c. For α = β this is the isosceles caliper of §14; in general the cut has direction
u(180° + α − β), the corner state of 15.3.

- **The cut equation.** u(90° − β) = (u(90° − s) + u(90° + d))/(2 cos α) and
  u(90° + α) = (u(90° + d) + u(90° + s))/(2 cos β). Hence C₁·u(90° − β) = (1 + k)/(2 cos α) and
  C₂·u(90° + α) = (1 + k − a sin s)/(2 cos β), and the atom equation p C₂·u(90° + α) + q C₁·u(90° − β) = 1
  (p = sin β/sin s, q = sin α/sin s) is equivalent to the displayed formula for k.
- **Segment lengths.** |T₂C₁| = r₁ = (k − cos 2α)/sin 2α, |C₂T₂′| = r₂ = (k + a sin d − cos 2β)/sin 2β, and
  |C₁C₂| = c = (1 − k cos 2α)/sin 2α + (1 − a sin s − k cos 2β)/sin 2β.
- **Length.** r₁ + c + r₂ = (1 + k)(tan α + tan β) + a(sin d − sin s)/sin 2β. With tan α + tan β = sin s/(cos α cos β),
  sin d − sin s = −2 cos α sin β and the formula for k this is 2 sin s − a cos s. Adding 2 tan t₁ (the two end
  tangents) and π − 2s − 2t₁ (the two arcs), and using a cos s = 2 tan t₁ (from cos s = 2 sin t₁):
  **len Γ = π − 2s − 2t₁ + 2 sin s = L(s)**, for every split of s.
- **Lemma (c ≥ 0).** Let P = ℓ₁ ∩ ℓ₂ = (a/2, (2 − a sin s)/(2 cos s)). Then
  u(90° + d)·P − k = ((cos d + cos s)/cos s)·(1 − cos s − ½ a sin s),
  and, with Δ := u(90° + d)·P − k, C₁ = P − (Δ/sin 2α) d₁ and C₂ = P + (Δ/sin 2β) d₂ give
  c = −(C₂ − C₁)·u(d) = (sin 2s/(sin 2α sin 2β))·Δ,
  with a positive factor (2s ∈ (110°, 118.5°), 2α, 2β ∈ (0°, 66.5°]). Since C₁, C₂ both lie on the cut line,
  C₂ − C₁ = −c·u(d) and |C₁C₂| = c. So c ≥ 0 ⟺ Δ ≥ 0 ⟺ tan(s/2) ≥ 1/(2 cos t₁). This holds with equality at s = 2ψ
  (it is tan ψ = 1/(2 cos φ)), and strictly for s > 2ψ because the left side increases and the right side decreases
  (t₁ decreases). So the cut is a genuine segment of the corner of the triangle T₂ P T₂′, independent of d.
- r₁, r₂ > 0 on the region: certified (below).
So Γ is a convex path (it follows its hull boundary, CCW, with single gap BA) of length L(s), and its hull has, by
outward normal: A [−90°, t₁], arc about B [t₁, 90° − s], C₁ [90° − s, 90° + d], C₂ [90° + d, 90° + s], arc about A
[90° + s, 180° − t₁], B [180° − t₁, 270°].

### 15.2 Upper bound: Γ escapes T(α, β) [A + C]
Escape ⟺ F(θ) = h(θ) + p h(θ + π + α) + q h(θ + π − β) ≥ 1 for all θ (§2). Any point X of Γ gives h(t) ≥ X·u_t,
and an arc gives its exact support on its own normal range.
- θ ∈ [t₁, 90° − s]: the triple (arc about B, B, B) gives exactly 1 + 0 + 0. θ ∈ [90° + s, 180° − t₁]: (arc about A,
  A, A) gives A·(u_θ + p u_{θ+π+α} + q u_{θ+π−β}) + 1 = 1 by balance. So F ≥ 1 there, identically.
- The other three intervals [x_L, x_R] are [−90°, t₁], [90° − s, 90° + s], [180° − t₁, 270°]. At their ends the
  vertex triples
    [−90°, t₁]: (A, C₂, C₁) at −90°, (A, B, B) at t₁;
    [90° − s, 90° + s]: (C₁, B, B) at 90° − s, (C₂, A, A) at 90° + s;
    [180° − t₁, 270°]: (B, A, A) at 180° − t₁, (B, C₂, C₁) at 270°
  give exactly 1: the atom equation (at ∓90°), a cos t₁ = 1 (at t₁ and 180° − t₁), C₁ ∈ ℓ₁ and C₂ ∈ ℓ₂ together
  with balance (at 90° ∓ s). For a vertex triple F_struct(θ) = Q·u_θ, so
  F_struct(θ) − 1 = Q·(u_θ − u_x) = 2 sin((θ − x)/2)·Q·u_{(θ+x)/2 + 90°},
  and near an end only the sign of Q·u_{(θ+x)/2+90°} matters.
- **[C] Certificate (scripts/proof/phase2_escape_cert.py, results/logs/phase2_escape_cert.log).** Ball arithmetic
  (python-flint arb, 100 bits). The region is covered by 218 boxes in (s, d) of size 0.25° × 1°, s from 2ψ to
  59.2493°. On each box, r₁, r₂ > 0 is checked, and each interval θ = x_L + λ(x_R − x_L), λ ∈ [0, 1], is split
  adaptively until every piece passes one of: Q_L·u(·) > 0 near x_L; Q_R·u(·) < 0 near x_R; or the generic lower
  bound (per slot, the max over the curve points A, C₁, C₂, T₁, T₂, T₁′, T₂′, the nearest arc points, and the arcs
  where the whole angle ball lies in their normal range; h ≥ 0 since B = 0 ∈ Γ) gives F ≥ 1.
  **All 218 boxes pass.** Negative control: demanding F ≥ 1 + 10⁻⁴ fails on every box tested (the zeros are real).
  The six end identities above are used by the certificate as exact facts (their one-line proofs are above); the
  script also checks that each is a ball containing 1.

### 15.3 Lower bound for convex paths: the ledger [A]
Use ν_s: unit density on [t₁, 90° − s] ∪ [90° + s, 180° − t₁] and an atom μ_s = 2 sin s, of total base mass L(s).
Integrating the escape inequality gives Σ_j h(v_j) ≥ L(s) (§2). The walk of §4, with φ → t₁ and 2ψ → s, is

  ½Z₀ | A-window | B-arc [t₁, 90° − s] | Z_q at 90° − β | Z_p at 90° + α | A-arc [90° + s, 180° − t₁] | B-window | ½Z₀,

where the A-window is [−90° + α, −t₁ − β] ∪ [−90° + s + α, α − t₁] and the B-window is
[180° + t₁ − β, 270° − α − 2β] ∪ [180° + t₁ + α, 270° − β].
- **Block separation ⟺ max(α, β) ≤ 2t₁(s).** The A-window ends at α − t₁ ≤ t₁ ⟺ α ≤ 2t₁; the A-arc ends at
  180° − t₁ ≤ 180° + t₁ − β ⟺ β ≤ 2t₁. The corner atoms lie strictly between the arcs since 0 < α, β < s.
- **Arc blocks.** Unit density, so R moves on the unit circle. At the start of the B-arc the state is unit because
  2 sin t₁ = cos s (the role of (I2)).
- **Corner (exact).** Before the corner R = d₁ = (−cos s, sin s). Removing qμ_s u(90° − β) = 2 sin α·u(90° − β) gives
  X = (−cos(α − β), −sin(α − β)) = u(180° + α − β), a unit vector, and removing pμ_s u(90° + α) = 2 sin β·u(90° + α)
  gives d₂ = (−cos s, −sin s). So |R| = 1 at every corner state, for every split of s.
- **Windows.** As in §4: the B-window spans 90° − t₁ < 90°; on it g(θ) = R(θ)·u_θ = −sin s·sin θ + (positive
  integrals of cos(σ − θ), σ − θ ∈ [0°, 90°)), so g ≥ 0 for θ ≥ 180°; on [180° + t₁ − β, 180°] only the q-image of
  the B-arc is present (that piece ends at 270° − s − β ≥ 270° − 3g* = 181.13° > 180°, because s + 2t₁(s) is
  increasing in s, so s + β ≤ s + 2t₁ ≤ 3g*; and the p-piece starts at 180° + t₁ + α > 180°), g is a single sinusoid
  with g = sin(2t₁ − β) ≥ 0 at the left end and g > 0 at 180°, so g ≥ 0 (the stretch is shorter than 180°). Hence d|R|²/dθ ≤ 0 across the block, from the unit tangent down to (0, −sin s).
  The A-window follows by σ ∘ reverse (T(α, β) ↔ T(β, α); the region is symmetric).
- **Consequence.** Every convex escape path has length ≥ L(s) (fan order, CW case by reflection, ties as in §4).
  One segment: cot α + cot β ≥ 2 cot(s/2) ≥ 3.517 > L(s).
- [N] cross-check: scripts/exploration/truncated_ledger.py and truncated_scalene.py (results/logs/truncated_scalene.log):
  max |R| = 1 to 10⁻⁹ inside the region, > 1 just outside.

### 15.4 Migrations and non-convex paths [A + C]
- **Lemma 5.1 carries over.** The early and late states are bounded by the scalar mass of a sector,
  (1 + p + q)(π/2 − t₁ − s) ≤ (1 + sec(s/2))(π/2 − t₁ − s) ≤ 0.6786 < 1 on the region (maximum at s = 2ψ; the crude
  bound (1 + sec g*)·(π/2 − φ − 2ψ) = 0.686 also suffices). The middle states are states of the walk of 15.3.
- **Λ-gap and placements (§6).** A non-convex standard path shorter than L(s) ≤ ζ has a gap of height
  h < L(s)/(1 + √2) ≤ ζ/(1 + √2) = 0.9437 < 1, so the placements of §6 are available unchanged.
- **[C] Five-point exclusion (scripts/proof/phase2_fivepoint.py, results/logs/phase2_fivepoint.log).** The exact
  certificate of §6, rerun on S_P = {α, β ≤ 2φ, 2ψ ≤ α + β ≤ 59.25°} ⊇ region (t₁(s) ≤ φ for s ≥ 2ψ): 57 cells,
  **worst certified bound 2.4182 > ζ ≥ L(s)**, 6 s. It certifies "longer than ζ", which is stronger than needed.
- **Anchored sweep.** Pure order theory, unchanged (Order.lean). So a non-convex counterexample would have a ledger of
  the form of Lemma 5.1, hence len ≥ L(s): a contradiction.
- **Imported lemmas (§7).** Lemmas A.4, A.5, A.6′, A.7 and the polygonal reduction use only "length < C" for the
  relevant constant C and h < w; both hold with C = L(s).

### 15.5 Status
- Every step above is analytic, or a finite certificate in exact or ball arithmetic. The new hand steps are the cut
  equation, the length identity, the c ≥ 0 lemma, the corner identity and the window bound with φ → t₁.
- **Lean (lean/LeanCert/MainP.lean, AnglesP.lean, IdentitiesP.lean).**
  - `five_point_exclusion_P_angles`: the five-point exclusion of 15.4 for every triangle of the region, stated in
    angles with conclusion "chain > L(s)", from the defining properties of φ, ψ only. The region is mapped into the
    k-region cot α, cot β ≥ 1.52, cot(α + β) ≥ 0.55 (wider than needed; the k-space certificate was regenerated for
    0.55: 518 boxes, worst bound 2.351 > 2.29), with `cot_s_lower` and `L_le` (L(s) ≤ 2.29, via
    2 sin s − cos s ≤ 1 + 2(s − arctan 4/3)) proved in Lean. Finite check by `native_decide`.
  - The identities of 15.1 and 15.3: the cut equation, C₁, C₂ on the cut, the chain length 2 sin s − a cos s, the
    total length L(s), the corner states, the apex offset, the cut-length identity c = (sin 2s/(sin 2α sin 2β))·Δ
    (`cut_len_eq`) and the c ≥ 0 criterion. Standard axioms only.
  - Not in Lean: the escape certificate of 15.2 (ball arithmetic), the ledger argument and the imported lemmas.
- **Round-4 review (REVIEW_NOTES_4.md, Gemini 4 Neon):** all of R1–R8 ✔, no errors; both certificates re-run and the
  Lean axioms confirmed. Edits made in response: the explicit c ↔ Δ identity above (and `cut_len_eq` in Lean), the
  end of the q-piece in the window bullet, 2g* = 59.2491°, the 15.3 cross-reference, and the two remarks below.
- **Sharpness.** Theorem P gives a sufficient condition. Its boundary max(α, β) = 2t₁(s) is sharp for 2ψ ≤ s ≤ 2g*:
  just outside it E < L(s) (Proposition S′, §15.7).
- The region ends at the isosceles point g* = 29.62°. Gibbs's phase 2 runs to about 30.8°; beyond g* block separation
  fails, and the ledger of ν_s exceeds 1 (by 1.0002 at g = 30°, §14), so a different measure would be needed there.
  **The range g* < g ≤ 30.8° remains open.**

### 15.6 Past g*: the truncated caliper is not optimal [N] (scripts/exploration/phase2_chord_test.py,
results/logs/phase2_chord_test.log)
On the isosceles line, replace the start of each end arc (normals [t₁, t₁ + ε] and the mirror) by its chord, rescale
to escape, and compare with L(2g):
- for g = 29.0° and 29.5° (inside the region, 2t₁ > g) every cut loses escape (ratio 0.99996 for ε = 1°): no gain;
- for g = 30.0° (2t₁ − g = −1.04°) the cut ε = 1° keeps escape exactly and saves 4.4·10⁻⁷; for g = 30.5°
  (2t₁ − g = −2.44°) the cuts ε = 1°, 2° keep escape and save 4.4·10⁻⁷ and 3.5·10⁻⁶ (= ε − 2 sin(ε/2)), while ε = 3° >
  g − 2t₁ loses escape.
So past g* the tilted truncated caliper can be strictly shortened, exactly by the mechanism of Proposition S with φ
replaced by t₁: once g > 2t₁, the escape constraints that touch the arc's first normals have slack. **Theorem P's
boundary is therefore sharp at the isosceles point g* too (numerically), and Gibbs's "phase 2 up to 30.8°" is not
the truncated caliper beyond 29.62°:** a simple chord cut already shortens it by 10⁻⁶–10⁻⁵, which coarse numerics
cannot distinguish, so the true optimum there is shorter by at least that much. Proposition S′ below proves the
mechanism along the boundary max(α, β) = 2t₁(s) for 2ψ ≤ s ≤ 2g* (its Case 2 uses α < 2t₁, which fails on the
isosceles ray past g*); **the isosceles ray itself is proved for g*+0.01° ≤ g ≤ 30.8° by Proposition S″ (§15.8).**
The optimum past g* is open.

### 15.7 Sharpness of Theorem P's boundary: Proposition S′ [A + C]

**Proposition S′.** Let 2ψ ≤ s ≤ 2g*, and let the larger angle exceed 2t₁(s) by at most 1°: say
2t₁ < β ≤ 2t₁ + 1°, α = s − β. Then E(T(α, β)) < L(s)·w. (The case α > β is the mirror image.) So for every point
of the boundary max(α, β) = 2t₁(s) of Theorem P, points just beyond it have E < L(s)w: the region cannot be enlarged
there, and Theorem P's formula fails just outside it.

*Set-up.* w = 1, Γ = Γ_{α,β} the tilted truncated caliper (15.1; defined for these parameters too), with
F(t) = h(t) + p h(t+π+α) + q h(t+π−β). Since s ≤ 2g* we have s ≤ 4t₁, so α = s − β < 2t₁ < β.
- **(E) Γ escapes T** for every such (α, β): certified (below). So F ≥ 1.
- **Construction.** Fix 0 < ε < min(α, β − 2t₁). Γ_ε replaces the B-arc piece of normals (t₁, t₁ + ε) by its chord
  (the B-arc spans 90° − s − t₁ ≥ 15.9° > ε). Length drops by ε − 2 sin(ε/2) > 0. As in Proposition S, h_ε = h outside
  I = (t₁, t₁ + ε) and 0 ≤ h − h_ε ≤ 1 − cos(ε/2) on I, so F_ε(t) ≥ F(t) − (1 + p + q)(1 − cos(ε/2)) when one of
  t, t+π+α, t+π−β lies in I, and F_ε = F otherwise. It suffices to bound F − 1 below, independently of ε, in three
  cases. (W): F(t) ≥ width(t+π) = h(t) + h(t+π), since p u_{t+π+α} + q u_{t+π−β} = u_{t+π}.

**Case 1: t ∈ I.** h(t) = 1 (B-arc), and t + π ∈ (180° + t₁, 180° + t₁ + ε) lies in B's cone [180° − t₁, 270°], so
h(t+π) = 0 = B·u. By balance F(t) − 1 = p h(t+π+α) + q h(t+π−β) ≥ q h(t+π−β), with h ≥ 0 since B = 0 ∈ Γ. Write
t + π − β = 180° − t₁ − δ, δ = β − t₁ − t ∈ (β − 2t₁ − ε, β − 2t₁) ⊂ (0°, 90°). The gain lemma with φ → t₁
(T₁′ = A + u(180° − t₁), segment T₁′B of length tan t₁ with outward normal 180° − t₁; Lean `gain_lemma` is stated for
any angle) gives h(t+π−β) ≥ T₁′·u = tan t₁ sin δ. So F(t) − 1 ≥ q tan t₁ sin(β − 2t₁ − ε) > 0. **This is the only
case that uses β > 2t₁.**

**Case 2: t + π + α ∈ I.** The width direction θ ≡ t + π lies in (t₁ − α, t₁ − α + ε) ⊂ (−t₁, t₁) (using ε < α and
α < 2t₁). By (W) with A, B: F(t) ≥ (A − B)·u_θ = sec t₁ cos θ > 1, with a bound independent of ε ≤ ε₀.

**Case 3: t + π − β ∈ I.** θ ≡ t + π ∈ (t₁ + β, t₁ + β + ε). Here θ lies in C₁'s normal cone [90° − s, 90° + d] and
θ + π in B's cone, so width(θ) = C₁·u_θ. Certified: C₁·u_θ ≥ 1.0407 for all θ ∈ [t₁ + β, t₁ + β + 1°] on the band.

*Conclusion.* Each case's lower bound on F − 1 is positive and does not grow worse as ε shrinks, while the loss is
O(ε²). So for small ε, Γ_ε escapes and len Γ_ε < L(s). □

*[C] Certificate (scripts/proof/phase2_sharp_cert.py, results/logs/phase2_sharp_cert.log).* Ball arithmetic on 214
boxes of size 0.25° × 0.5° in (s, d) covering the band (both orientations). For every box: (E) by `check_box` of
phase2_escape_cert.py (unchanged); for the boxes with β the larger angle, the cone conditions of Case 3 and
C₁·u_θ − 1 ≥ 0.0407 on the θ-ball. All 214 pass.

*Numerical illustration (15.6).* On the isosceles line at g = 30.5°, the cut ε = 2° keeps escape exactly and shortens
the curve by 3.5·10⁻⁶.

*What this does and does not show.* Theorem P's boundary max(α, β) = 2t₁ is sharp along its whole length
(2ψ ≤ s ≤ 2g*). The other edges of Theorem P's region are s = 2ψ, where it meets Theorem A, and the isosceles endpoint
g*. The optimum past the boundary is not determined.

*Round-6 review (REVIEW_NOTES_6.md, Gemini 4 Neon):* S1–S6 and T1–T6 all ✔; phase2_sharp_cert.py re-run and the
controls repeated. The reviewer pointed out that §15.6 overstated S′ (it does not cover the isosceles ray s > 2g*);
§15.6 now says so. Other edits: §15.5's sharpness bullet, the T′/T″ cross-references, the tightest T″ box, and a
failure counter with nonzero exit in asym_cert.py.


### 15.8 The isosceles ray past g*: Proposition S″ [C]

**Proposition S″.** For every g with g* + 0.01° ≤ g ≤ 30.8° (g* = 29.6246°),
  E(T(g, g)) ≤ L(2g)·w − 2(ε − 2 sin(ε/2))·w < L(2g)·w
for an explicit ε = ε(g) > 0 (from 0.014° near the lower end to about 1.2° at 30.8°). So past g* the truncated caliper
is not optimal anywhere on this range, which contains the part of Gibbs's reported "phase 2" (up to about 30.8°)
beyond g*.

*Proof.* Let Γ_ε be the truncated caliper of T(g, g) (15.1, with α = β = g) with chords cut at both arc ends: the
B-arc piece of normals (t₁, t₁ + ε) and the A-arc piece of normals (180° − t₁ − ε, 180° − t₁) are replaced by their
chords. Its length is L(2g) − 2(ε − 2 sin(ε/2)) (15.1's length identity holds for s ≥ 2ψ; r₁, r₂ > 0 are checked).
It remains to show that Γ_ε escapes T(g, g): F(θ) ≥ 1 for all θ.
- On the shortened arc windows [t₁ + ε, 90° − s] and [90° + s, 180° − t₁ − ε], F ≥ 1 identically, by the same triples
  as in 15.2.
- The three remaining intervals are [−90°, t₁ + ε], [90° − s, 90° + s], [180° − t₁ − ε, 270°]. Exact zeros of F − 1
  sit at −90°, 90° ∓ s and 270°, and are factored out as in 15.2. Past g* neither cut end is a zero: by the reflection
  symmetry of T(g, g) and Γ_ε, F − 1 at t₁ + ε and at 180° − t₁ − ε has the same positive slack
  ≈ p tan t₁ sin(g − 2t₁ − ε) (one slot is supported by T₁ or T₁′ instead of B or A), and the certificate's generic
  bound F_low ≥ 1 certifies both ends directly (the end triples pass the identity check but the factored test never
  fires there — round-7 review).
- **[C] Certificate (scripts/proof/phase2_ray_cert.py, results/logs/phase2_ray_cert.log).** Ball arithmetic on g-boxes
  (0.0001° on [29.6345°, 29.6346°], 0.005° on [29.6346°, 29.6746°], 0.05° on [29.6746°, 30.8°]), with
  ε = ½(g₀ − 2t₁(2g₀)) per box, rounded down to a dyadic. All 83 boxes pass; 29.6345° < g* + 0.01° = 29.63457°.
- **Negative controls.** ε = 1.5(g − 2t₁) fails on every box tested; any cut (ε = 0.2°) at g = 29.0° and 29.4°,
  inside Theorem P's region, fails, as Proposition S′'s analysis requires. □

*Limit.* Within about 0.002° of g* both ε and the slack are too small for the certificate at 100 bits; the range
(g*, g* + 0.01°) is not covered. Combined with Theorem P: on the isosceles line E = L(2g)w for ψ ≤ g ≤ g*, and
E < L(2g)w for g* + 0.01° ≤ g ≤ 30.8°.

## 16. Past the arc boundary of Theorem A: the kinked caliper [N, exploratory]

Step 1 of the programme "next exact regime" (scripts/exploration/arcphase_family.py, arcphase_scan.py,
arcphase_collinear.py; results/logs/arcphase_scan.log, arcphase_collinear.log).

*Method.* Triangles T(α, β) with β = 2φ + d just past Theorem A's arc boundary (α + β ≤ 2ψ). Curves are evaluated
exactly: support functions of points and arcs in closed form, the escape minimum on a 2·10⁵-point grid refined by
1-D minimisation. Checks: Zalgaller's curve gives ζ to 10⁻¹⁰, and Proposition S's chord cuts save exactly
ε − 2 sin(ε/2).

*Family.* A → V → (straight) → point u(τ) of the unit circle about B → arc about B over [τ, 90° − 2ψ] → rest of
Zalgaller's curve. With A, the corner and the A-side arc also free (7 parameters) the gain at d = 2°, α = 10° is
6.78·10⁻⁶; with them fixed (V, τ free) it is 6.60·10⁻⁶; so these other parameters matter at the 1% level only.

*Findings.*
- **The gain depends on β only** (identical at α = 5°, 10°, 15°): the change is local to the start of the B-arc.
- **Gain ≈ d³/6** (d = β − 2φ, radians): 8.9·10⁻⁸, 8.5·10⁻⁷, 6.6·10⁻⁶, 2.2·10⁻⁵ at d = 0.5°, 1°, 2°, 3°, against
  d³/6 = 1.1·10⁻⁷, 8.9·10⁻⁷, 7.1·10⁻⁶, 2.4·10⁻⁵. Four times the best chord cut (d³/24).
- **The arc now starts at τ ≈ β − φ** (τ − φ = d + 0.004° to 0.03°). This is exactly the value at which the ledger's
  block separation is restored: the B-window (leg images of the B-arc) starts at 180° + τ − β ≥ 180° − φ iff
  τ ≥ β − φ.
- **The optimal V lies on the straight segment from A to u(τ)**: sliding V along it changes neither the length nor the
  escape minimum. So the optimum in this family is the **kinked caliper**: the end tangent A → u(φ) and the B-arc
  piece [φ, τ] are replaced by the single segment A → u(τ), with a kink at u(τ). With τ fixed at β − φ the gain is
  6.53·10⁻⁶ (vs 6.60·10⁻⁶ with τ free).
- The escape condition's tight set for the kinked caliper (τ = β − φ) is the two arc windows and the gap atom only;
  no new direction becomes tight. So the calibration of a kinked caliper would need a different measure near the kink:
  that is step 2.

*Not established.* Whether the kinked caliper (with A and the corner re-optimised) is the true optimum, the exact
value of τ, and a closed form for the gain. The same mechanism should apply past Theorem P's boundary (§15.7).

*Step 2 (dual structure; scripts/exploration/arcphase_dual.py, arcphase_smooth.py, arcphase_tight.py and logs).*
- **SOCP duals are unusable at this scale.** Polishing a polyline of the optimum lowers its length by 4·10⁻⁴
  (rotation sampling), 60 times the effect being studied, so its multipliers do not describe the exact optimum.
- **The kink is genuine.** Replacing it by an arc of radius ρ tangent to the unit circle at τ: the optimum is ρ → 0
  (gain unchanged), at α = 5°, 10°, 15° and d = 2°, 3°. The heuristic ρ = 1 − q is wrong.
- **One new tight direction.** At the fully optimised kinked caliper (a, τ, C, a₀ free; d = 2°, α = 10°) the only
  isolated tight direction outside the arcs and the gap is θ* = β − φ (18.618°), with slots (u(τ), B, B); its third
  slot is exactly 180° − φ, the end of the A-arc. So the calibration measure gains an atom at β − φ, where block
  separation is restored.
- **Not yet consistent.** For an exactly tight ledger the jump at the kink, e_seg − t(τ), would have to point along
  θ* (forcing the segment normal to be 2θ* − τ ≈ 18.5°), but the optimised segment has normal ≈ 16.7°. Either the
  measure has a further component or the family lacks a degree of freedom (C and a₀ move by 10⁻⁶–10⁻⁵ at the optimum).
- **Resolution.** Two full optimisations give gains 6.85·10⁻⁶ and 6.69·10⁻⁶ (Nelder–Mead at this precision): the
  structure is reliable, digits below 10⁻⁷ are not. A closed form needs the optimality (KKT) conditions solved directly.

*Step 2b: closed-form calibration ansatz — does not exist.* Ansatz: both arcs kept, a kink K at the start of the B-arc,
measure = Zalgaller-type arcs (density 1) + gap atom μ (split f) + one atom m* at θ*. Exact tightness forces:
1. Arcs: on each arc window the other two slots land on an endpoint (B, resp. A), so F ≡ 1 there forces each arc to be
   the unit circle about that endpoint.
2. The state on the segment A → K is (0, fμ) + ∫ u over the A-arc; its x-component −sin n₁ equals sin φ_A − sin σ,
   and with the A-arc ending at 180° − φ_A (tangent through B, a cos φ_A = 1) and the corner relation σ = 180° − ω,
   μ = 2 cos ω (from the corner states), this gives n₁ = φ_A: the segment keeps Zalgaller's direction.
3. The kink jump t(n₁) − t(τ) = m* u(θ*) forces θ* = (n₁ + τ)/2, m* = 2 sin((τ − n₁)/2); with n₁ = φ and θ* = β − φ
   (the observed tight direction) this is τ = φ + 2d — consistent with block separation.
4. But tightness at θ* fails: its slots are (K, B, B), so F(θ*) = K·u(θ*) = cos(τ − θ*) < 1 unless θ* = τ (no kink).
   Equivalently K = u(τ) cannot lie on the segment from A with normal φ unless τ = φ.
So no calibration of this type certifies a kinked curve with tight unit arcs. Numerically, the optimised kinked caliper
escapes only after a uniform rescale by 1/cos(τ − θ*) ≈ 1 + 1.4·10⁻⁶, which leaves its arcs slack and unable to carry
measure. **Conclusion (for this ansatz):** no density-1 calibration with a single kink atom certifies a kinked caliper;
together with the numerics this strongly indicates that the true optimum past the arc boundary is not a kinked caliper
and that its arcs leave the unit circle near the kink (as the "shoulder" arcs of the golden-gnomon solution do).
The kinked caliper remains a certified-quality competitor (E < ζw by about d³/6), not the optimum.

*Step 3: shoulder ansatz — also fails (scripts/exploration/arcphase_shoulder.py).* In the overlap window
θ ∈ (φ, β − φ) the third slot lands on the A-arc. Requiring F ≡ 1 there with the first slot on a new arc forces that arc
to have radius r = 1 − q and centre q·a·u(β) (a = sec φ_A), and a common tangent with the unit B-arc exists exactly at
normal n = β − φ_A — the tight direction β − φ seen numerically. With the A-arc end φ_A and the shoulder start s₁ solved
from tangency and the ledger's x-component (2 equations, 2 unknowns; solutions exist, residual < 10⁻¹²), the resulting
curve escapes (min F = 1) but is **longer than ζ by 0.08–0.19** (α = 5°–15°, d = 1°–2°), and it moves A by about 0.5°
where the numerical optimum moves it by 10⁻⁶. The reason: along the shoulder the ledger needs vector density 1 for the
state to stay the unit tangent, so the measure's mass grows by 1 per radian while the shoulder's length grows by
r = 1 − q < 1 per radian; length and mass cannot both balance. **Conclusion of §16:** neither a single kink nor a
constant-radius shoulder can be calibrated by a density-1 Zalgaller-type measure. A calibrated optimum past the arc boundary needs measure density ≠ 1 near
the arc start, or extra atoms, so that length and mass balance; its structure remains open.

## 17. Parallelograms: the disjunctive calibration does not extend [N, negative]

(scripts/polygons/parallelogram_map.py, results/logs/parallelogram_map.log.) A parallelogram of minimum width 1 is
S ∩ S₂, S its width strip and S₂ the strip between the slanted sides (slant θ, width h₂ = L sin θ ≥ 1). The two strips
constrain independent translations, so a curve escapes iff at every rotation its width across S is ≥ 1 or its width
across S₂ is ≥ h₂: the same disjunction as for trapezoids, with the leg triangle replaced by S₂.
- Parallelograms with θ ∈ {40°, …, 80°}, L ∈ {1.2, …, 3.6} not already covered by Corollary G or G′ (Jones–Schaer):
  the worst-case ledger over all switching sets is ≥ 1.079 for every one (atom on the strip; switching the atom is
  worse), so the method certifies none.
- Reason: as h₂ grows the S₂ option carries vectors of mass 1/h₂ → 0, so the worst case is "delete any subset of
  Zalgaller's sources", whose ledger plateaus at 1.0789. For trapezoids the leg-triangle option carries vectors of
  comparable size (H₁ close to 1), which is what kept the ledger inside the disc.
- What would be needed: restricting the switching sets geometrically. A direction t can only be switched if the
  path's width is < 1 across t and ≥ h₂ across t + θ, which a curve shorter than ζ rarely achieves. That is a new
  calibration idea, not an extension of the current one.
- (Trivial bound, for the record: if h₂ ≥ ζ then E = ζ, since a curve of length < ζ has width < ζ ≤ h₂ in every
  direction; this is dominated by Corollary G′.) Kites have not been tried; they are expected to behave similarly.

*Follow-up (restricted switching sets).*
- **First-order obstruction** (θ = 60°, h₂ = 1.5): on the part of the walk where the strip-only state lies on the unit
  circle (712 of 1198 positions), switching a single source pushes |R| outward for 262 of the 300 arc sources at some
  position (35% of all source–position pairs). So a restriction of the switching sets would have to forbid switching
  almost entirely for curves shorter than ζ, which is as hard as the theorem itself.
- **Which parallelograms are candidates at all** (scripts/polygons/parallelogram_numerics.py, multistart polyline
  optimisation, noise ~3·10⁻⁴; results/logs/parallelogram_numerics.log): short or steep ones have E clearly below ζ
  ((θ, L) = (80°, 1.6): 2.038; (70°, 1.2): 1.856), as for Deng's thin rhombi; longer ones show no improvement on ζ
  ((60°, 2.0), (40°, 2.4), (50°, 2.8): best 2.2788–2.2790). So E = ζ is plausible for the longer uncovered
  parallelograms, but the disjunction "width ≥ 1 across S or ≥ h₂ across S₂" is genuinely non-convex and the
  Zalgaller-measure calibration cannot certify it. A proof needs a different certificate (for instance a contact-order
  case tree as in Keller's method, which however yields E ≥ ζ − δ rather than equality).

*Idea 1: split by whether the path fits the width strip (scripts/polygons/para_classb.py, para_classb_scan.py,
para_casetree.py; results/logs/para_classb*.log).* Every escape path of a parallelogram K either escapes S too (length
≥ ζ by Zalgaller) or fits S at some rotation ("class (b)"), where it must be h₂-wide across S₂. So E(K) = ζ iff every
class-(b) escape path has length ≥ ζ.
- Classifying all local optima of the general solver by minimum width: for (70°, 1.2) and (80°, 1.6) every optimum is
  class (b) and is **the long diagonal as a segment** (1.8563, 2.0384 = √((L + cot θ)² + 1)); for (60°, 2.0),
  (40°, 2.4), (50°, 2.8) none of 24 local optima is class (b), and the shortest class-(b) path found directly is again
  the diagonal (2.765 for (60°, 2.0)).
- **Conjecture (parallelograms away from the thin-rhombus regime):** E(K) = min(ζw, diam K) — the analogue of the
  Jones–Schaer rectangle criterion. It cannot hold for all parallelograms (Deng's thin rhombi have bent optima below
  both); where the bent-optimum regime ends is open. **Prior result (Finch–Wetzel 2004, fat forests):** E(K) = diam K
  whenever K contains a 60° rhombus whose long diagonal is a diameter of K; for parallelograms this covers all rhombi
  with angle 60°–90° and a two-parameter family of fat parallelograms, including K(70°, 1.2) used as a control here.
- **Towards a proof for the long ones:** the class-(b) margin is large (2.765 vs ζ = 2.278 at (60°, 2.0)). A case tree
  with 1–2 test rotations certifies only ≈ h₂ (1.73); the binding rotation aligns the curve with the long diagonal and
  depends on the curve's own direction, so a fine rotation grid is needed and the tree grows quickly. Better ingredient:
  the order-free bound len ≥ ½ per(conv) = ½∫₀^π w(θ)dθ, exact for segments, combined with the disjunctions on w.

*Approach (1): the hull's width function (scripts/polygons/para_width_lp.py).* For K = S ∩ S₂ a curve fits K at
rotation ρ iff w(90° + ρ) < 1 and w(90° + θ + ρ) < h₂ (two independent translations), so escape is a condition on the
width function w of the hull C alone: with U = {ρ : w(90° + ρ) < 1}, escape ⇔ w ≥ h₂ on U + θ. And an open curve has
length ≥ per(C) − diam(C) (close it with its end chord). For a given U these constraints are linear in the support
function, so min (per − w(d)) is an LP (support function on a 1° grid; d scanned). Window position is irrelevant
(rotating C shifts U).
- A sharper bound than in Cor. G′ is not available from the band alone: bounding the sheared extent of a thin curve
  gives exactly Corollary G′.
- **Results (floating point, single-interval U of half-width hw):**
  (60°, 2.0): 2.327 (hw → 0), increasing in hw, infeasible beyond 24° — **all > ζ = 2.278**;
  (50°, 2.8): 2.664 and up — **all > ζ**;
  (40°, 2.4): 2.231 at hw → 0 — **below ζ, so the bound fails there**.
  Two-component U (tiny at 0 plus an interval elsewhere) only raises the bound or makes it infeasible (60°, 2.0).
  Control (70°, 1.2), where E = 1.856 (the diagonal): the bound falls to 1.94 at hw = 30° and must reach the
  diagonal near the segment's window 32.6°; nothing exceeds the true value. Half the perimeter alone is too weak
  (2.03 for (60°, 2.0)).
- **What a proof still needs:** (i) all sets U, not only intervals (a branch and bound over grid directions with LP
  bounds; each node needs a scan over the diameter direction d); (ii) rigour for the discretisation (polygon perimeter
  vs per(C), constraints only at grid directions — both go the safe way up to a factor 1 + O(Δ²)); (iii) exact or
  interval arithmetic for the LP certificates. The margin is 0.049 for (60°, 2.0) and 0.386 for (50°, 2.8).

**Theorem Q (two parallelograms) [C; round-7 review passed].** For the parallelograms K of minimum width 1
with slant θ and base L
  K(50°, 2.8) and K(60°, 2.0),
E(K) = ζ, and Zalgaller's curve is a shortest escape path. Neither contains a triangle of Theorem A or a 1 × 2.047
rectangle with the right width, so Corollaries G and G′ do not apply.

*Proof.* E ≤ ζ since K lies in its width strip S. Let Γ escape K with length ℓ < ζ; we derive a contradiction.
1. By Zalgaller, Γ does not escape S, so the set U = {ρ : w(90° + ρ) < 1} is a nonempty open set (w the width function
   of C = conv Γ). Rotate Γ so that 0 ∈ U.
2. K = S ∩ S₂ (independent translations), so Γ fits K at rotation ρ iff w(90° + ρ) < 1 and w(90° + θ + ρ) < h₂.
   Escape: for each ρ, either ρ ∉ U (w(90° + ρ) ≥ 1) or ρ ∈ U and w(90° + θ + ρ) ≥ h₂.
3. Grid of outer normals with step Δ = 5° (Δ | θ); h_j the support values of C there; P the circumscribed polygon.
   - per(C) ≥ cos(Δ/2) per(P): touch points q_j ∈ C on edge j of P lie in cyclic order, and the chord q_j q_{j+1} is
     ≥ cos(Δ/2)·(|q_j V| + |V q_{j+1}|), V the vertex between the edges.
   - diam C ≤ max_k W_k / cos(Δ/2), since the width is sublinear.
   - ℓ ≥ per(C) − diam(C) (close Γ with its end chord). So ℓ ≥ cos(Δ/2)·2tan(Δ/2)·Σh_j − max_k W_k / cos(Δ/2).
   - h_j are support values of C, so edge_j(h) ≥ 0; the translation gauge h_0 = h_{N/4} = 0 and the box |h_j| ≤ 5
     (diam C ≤ ℓ < ζ) are valid.
4. Branch and bound over U ∩ grid (each grid rotation in U, not in U, or undecided; undecided gives no constraint), each
   node bounded by min over d of an LP. [C] scripts/polygons/para_bnb_cert.py: every bound used to prune is certified
   by weak duality in ball arithmetic (100 bits; HiGHS multipliers clipped to their signs, residual absorbed with the
   box), infeasible nodes by a certified positive minimal violation; against a rigorous upper bound for ζ.
   K(50°, 2.8): 11 nodes, smallest certified bound 2.3601. K(60°, 2.0): 395 nodes, smallest certified bound 2.27874
   (margin 4.5·10⁻⁴). Every branch is pruned, so no such Γ exists. □
- Negative control: K(70°, 1.2), where E = 1.856 < ζ, leaves 21 unpruned leaves (not certified). K(40°, 2.4) is not
  closed by this method (leaf bound 2.227 < ζ), consistent with the LP scan.
- Not yet: other parallelograms or a region of them (box certificates in (θ, L)), Lean, independent review.

**Theorem Q′ (a region of parallelograms) [C; round-7 review passed].** Let K be a parallelogram of minimum
width 1 with slant θ and base length L (h₂ = L sin θ ≥ 1). If 40° ≤ θ ≤ 80° and L ≥ L_low(θ), where
L_low = 2.8 on [40°, 42.5°), 2.6 on [42.5°, 47.5°), 2.4 on [47.5°, 55°), 2.2 on [55°, 67.5°), 2.0 on [67.5°, 72.5°),
2.2 on [72.5°, 80°],
then E(K) = ζ. (For L ≥ √(ζ² − 1) + cot θ this is Corollary G′; the new part is the band between L_low and that line,
about 0.4–0.6 wide in L.)

*Proof.* K(θ, L₀) ⊂ K(θ, L) ⊂ S for L ≥ L₀ and E is monotone under inclusion, so it suffices to show
E(K(θ, L_low(θ))) = ζ (round-7 review; this makes Corollary G′ unnecessary here). As Theorem Q, on boxes θ ∈ [t₀, t₁]
(inside one 5° grid cell, width 0.25°) with L₀ = L_low(θ) exact. The only change: for ρ ∈ U the condition W(90° + ρ + θ) ≥ h₂ is replaced by the implied constraint
a(x₀) W_j + b(x₁) W_{j+1} ≥ L₀ sin t₀, where x = θ − mΔ is the offset inside the cell, a(x) = sin(Δ − x)/sin Δ,
b(x) = sin x / sin Δ (W sublinear and ≥ 0; a decreasing, b increasing; sin increasing on the box). [C]
scripts/polygons/para_region_cert.py, mode `bottom`: one box per 0.25° θ-cell at L₀ = L_low(θ) (exact decimal as an
arb ball), 160 boxes, no failures (results/logs/para_region_cert.log, last line). □
(The earlier runs `region`, `topup`, `extend` — 660 boxes from L_low up to the Cor. G′ line, with L₀ entered as a
binary float, which for 2.2 and 2.6 sits 10⁻¹⁶ above the decimal — are superseded by `bottom`.)
- *How the region was chosen:* a sample map (results/logs/para_region_map.log; 187 small boxes over θ = 40°–80°,
  L = 1.6–3.6): 129 certified, 46 of them outside Cor. G′; the region follows the certified samples.
- Below L_low the method fails (e.g. (60°, 2.0) certifies only as a point, margin 4.5·10⁻⁴); short parallelograms have
  E < ζ (the diagonal). Consistent with the conjecture E = min(ζw, diam K) on this family, which is not proved.

*Round-7 review (REVIEW_NOTES_7.md, Gemini 4 Neon):* Theorems Q, Q′ (Q1–Q6) and Proposition S″ (S1–S3) all ✔, S4 ?
(a 3·10⁻⁵ deg sliver below 29.6346°, now certified). Edits made: §15.8's description of the cut ends; the S″ range;
Theorem Q′'s proof reduced to the bottom boxes by monotonicity, with L₀ exact; scope of the §16 conclusions; credit to
Finch–Wetzel's fat-forest theorem and tighter conjecture wording in §17; nonzero exit codes in para_region_cert.py and
a `continue` bug in the exploratory para_bnb.py.
