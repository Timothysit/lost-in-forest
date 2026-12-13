# Direction A: thin triangles and Zalgaller's curve (working notes, 2026-12-13)

Setup: triangle T with base angles α ≤ β on its longest side c, minimum width w. The scaled Zalgaller curve gives
**E(T) ≤ ζ·w for every triangle**, because the curve has width ≥ w in every direction. The question is when this is
an equality.

## Numerics (escape.py, thin_scan.py; results/scan_*.json)
The optimizer reproduces the strip (2.27873 against the exact 2.27829), the equilateral triangle (0.981981, exact)
and the golden gnomon (1.28280 against 1.28268). Accuracy is about 2e-4, set by approximating arcs with 57-vertex
polylines. Comparisons are made against the strip optimum computed at the same discretization, so this error
largely cancels: the noise in the ratio is about ±5e-5.

- Isosceles: ratio = 1 up to 27°. It drops below 1 from about 27.6°, with a deficit ∝ (θ − 27.6°)².
  - Mechanism: Zalgaller's 110° corner C is cut off by a short segment. This is the "Tunnel" branch, which
    continues to the golden gnomon.
- Scalene grid plus fine scan: E = ζw numerically holds on approximately
  **{α + β ≤ 2ψ} ∩ {β ≤ θ₂}**, with θ₂ = 2φ = 33.237° (exact, see below; the onset is gentle, ~cubic).

## Zalgaller's curve: structure and constants
- Constants: φ = arcsin(1/6 + 4/3·sin(arcsin(17/64)/3)) = 16.618°; tan ψ = sec φ / 2, so ψ = 27.555°.
- Shape: endpoints A and B, one corner C (normal cone 4ψ ≈ 110.2°), and arcs A→C (centred on B) and C→B
  (centred on A), each spanning 90° − φ − 2ψ.
- Tight width directions: the two arc ranges, plus the hull edge AB direction, which has C opposite.
- Dual multipliers (numerical): 1.6419 at the edge-AB direction, about 0.318 on each arc; they sum to ζ.
  Stationarity at C gives **μ = 2 sin 2ψ = 1.64052 exactly**.

## First-order mechanisms
1. **Corner truncation at C** (corner_criterion.py).
   - A cut of depth d saves s·d of length.
   - It costs μ·d in the strip, but only μ·l_T·d in the triangle.
   - Optimizing over the cut direction, the cut is profitable iff **α + β > 2ψ = 55.11°**.
   - For isosceles triangles this gives base angle ψ = 27.555°, matching Temerev–Doria's numerical "27.6°".
   - Check (corner_test.py, results/logs/truncate_opt.log). Start from the exact curve, cut C, re-optimise
     locally, and compare with re-optimising the uncut curve under the same settings:

     | (α, β) | α+β−2ψ | gain |
     |---|---|---|
     | (27.06, 27.06) | −1.0° | −5e-7 (the cut hurts) |
     | (25, 29.61) | −0.5° | −5e-7 |
     | (28.06, 28.06) | +1.0° | +8.4e-5 |
     | (25, 31.61) | +1.5° | +1.9e-4 |
     | (29.06, 29.06) | +3.0° | +7.3e-4 |

     The gain is ∝ (excess)², as expected for a first-order profit with optimal depth ∝ excess, and it
     extrapolates to 0 at α+β = 2ψ. The scalene point confirms that the criterion depends on the sum, not on the
     isosceles base angle.
   - A bare cut followed by uniform rescaling never pays (gain exactly 0): the cut must be paid for at the dual
     price μ, which needs the rest of the curve to re-optimise. The plain local optimiser also never finds the
     cut by itself, because it is a combinatorial (kink-splitting) move, so the seed runs in the scans cannot see
     this mechanism. Only the free runs, or an explicit cut, can.
2. **Arc / endpoint cones** (exact geometry in zalgaller.py).
   - Coordinates: B = 0, A = (sec φ, 0), C = (tan ψ, 1). The path is A → tangent (length tan φ) → unit arc about B
     from angle φ to 90° − 2ψ → tangent (length tan ψ) → C, then the mirror image to B.
   - At an arc direction t the triangle constraint reduces to the strip constraint iff the endpoint opposite the
     arc is the support point on all of [t+π−β, t+π+α] (h_v is linear in the normal for a fixed point v).
   - B's normal cone is [180° − φ, 270°] (width 90° + φ), measured from the direction BA. The B-arc normals at B
     fill [180° + φ, 270° − 2ψ]. The slack is therefore **2φ** on one side and **2ψ** on the other. The A-arc is
     the mirror image, so both orientations are needed: **max(α, β) ≤ θ₂ = 2φ = 33.2369°**.
   - Violating it frees a sliver of arc of angle δ = β − 2φ, which can be replaced by a chord. The saving is
     ∝ δ³ (arc minus chord), matching the gentle onset.
   - Check (onset_scan.py, exact seed, results/logs/onset_*.log): the gain is ≤ 0 (|·| < 4e-9) at β = 33.0,
     33.15 and 33.30. It is +7e-9 at 33.45, +4.7e-8 at 33.6 and +4.6e-7 at 34. This is consistent with an onset at
     2φ = 33.237°: at β = 33.30 the predicted gain is ~2e-10, below the noise.
   - The earlier estimate of 33.5–33.7° came from the cones of the discretised numerical path.

## Conjecture A
E(T) = ζ · minwidth(T) **iff** α + β ≤ 2ψ (= 55.1107°) and max(α, β) ≤ 2φ (= 33.2369°), where α, β are the angles at the ends of the
longest side.

## Next steps
1. ~~Closed-form curve, exact θ₂, and confirmation of both boundaries~~ — done: θ₂ = 2φ, and both mechanisms
   were checked from the exact curve (zalgaller.py, onset_scan.py, corner_test.py).
2. Lower bound inside the region. Approach: adapt the balanced calibration of Temerev–Doria. Inside the region the
   triangle constraints near the tight set coincide with the strip constraints, so a strip calibration
   (Zalgaller / Adhikari–Pitman) should transfer. The hard part is the global "rigidity" step that rules out far-away
   competitors.
3. Certified two-sided numerics (Keller-style) at a few interior triangles, as evidence.

## Lower bound via balanced support calibration (calibration.py)

The framework is from Temerev–Doria 2607.24483 §3–4 (their Remark 4.6 says it applies to any triangle).
- **Source measure** ν, in Zalgaller's frame:
  - density 1 on the B-arc normals [φ, 90° − 2ψ] and on the A-arc normals [90° + 2ψ, 180° − φ];
  - an atom μ = 2 sin 2ψ at −90° (the normal of AB, away from C);
  - total mass π − 2φ − 4ψ + 2 sin 2ψ = ζ, using **sin 2ψ = tan φ + tan ψ**.
- **Triangle inequality** at source t, with width normalised to 1:
  h(t) + p·h(t+π+α) + q·h(t+π−β) ≥ 1, where p = sin β / sin(α+β) and q = sin α / sin(α+β), and
  u_t + p·u_{t+π+α} + q·u_{t+π−β} = 0.
  This is the strip's vector u_{t+π} split in two.
- **Sandwich.** Integrating against ν gives Σ h(v_j) ≥ ζ. Abel summation gives Σ h(v_j) = Σ R_{i+1}·(P_{i+1} − P_i)
  ≤ len, provided every suffix state |R_i| ≤ 1.
- **On Zalgaller's curve the calibration is exactly tight.** S = len = ζ, and the ledger R is the unit tangent
  (|R| = 1 + 1e-8 numerically, after the atom is split between A and B).

### Ledger on saved optimal paths (ledger_scan.py → results/ledger_saved_paths.json)
The atom is aligned with a hull-edge normal and split between that edge's two ends.
- **Inside the region:** every optimal path has max|R| = 1.00000.
- **Outside:** max|R| > 1, starting exactly at the boundary: (25,31) gives 1.0073, (28,28) gives 1.008, β = 35
  gives about 1.0001. It grows steadily further out.

### Competitors (competitor_scan.py → results/competitors.json, results/uncertified_competitors.png)
- 490 local optima from random starts, for T(10,20), (20,30), (25,29), (5,32) and (15,15).
- Every path shorter than 1.15ζ is certified (max|R| ≤ 1 + 1e-4).
- The 23 uncertified paths all have len ≥ 1.155ζ, and **all are non-convex Z-shaped paths ("zees", two gaps)**.

### KEY LEMMA (convex case): path-independent angular ledger
- Take a convex standard path, traversed CCW, so its hull vertices are visited in boundary order and there is one
  gap AB. Rotate ν so that the atom lies on the gap normal.
- Every vector is then assigned in **CCW angular order from the gap normal**. The ledger states are therefore a
  subset of R(θ) = Σ {vectors with direction in [θ, gap + 2π)}, plus the atom split. This depends only on (α, β),
  not on the path. CW paths reduce to T(β, α) by reflection.
- `angular_ledger()` computes this. **On a 1° grid of 2176 triangles, max|R| ≤ 1 holds iff α+β ≤ 2ψ and
  max(α, β) ≤ 2φ (0 mismatches).**
- Analytic content:
  - The window blocks do not interleave with the arc blocks iff max(α, β) ≤ 2φ. The A-window ends at −φ+α and
    the B-arc starts at φ; the A-arc ends at 180°−φ and the B-window starts at 180°+φ−β.
  - Corner C: the state before is the unit tangent d₁ = (−cos 2ψ, sin 2ψ). Removing the q-piece first gives
    X = d₁ − qμ·u_{90°−β}, and
    sin(α+β)·sin(2ψ−β) − sin α·sin 2ψ = −sin(α+β−2ψ)·sin β.
    So **|X| ≤ 1 iff α + β ≤ 2ψ**: the calibration's unit-disk condition at C is the corner-truncation threshold.
  - Arc blocks: only role-0 vectors, so R rotates along the unit circle exactly as Zalgaller's tangent does.
  - **Still to write:** an analytic bound for the states inside the two endpoint window blocks, where p- and
    q-pieces interleave by angle (in the style of Temerev–Doria's radial monotonicity (4.14)). Numerically safe.
- **Consequence (modulo that write-up): every convex escape path of T in the region has length ≥ ζ·w.**

### Remaining for the full theorem: non-convex paths (rigidity)
- After the standard polygonal reduction (Temerev–Doria Prop. A.1), a non-convex standard path has at least
  2 gaps. Numerically the shortest such escape paths are zees at ≥ 1.155ζ w, a 15% margin.
- Candidate tools:
  - Adhikari–Pitman surgery / the T–D two-gap estimate (len ≥ (1+√2)h for a gap of strip width h with the arch
    crossing). This needs h ≥ ζw/(1+√2) ≈ 0.944w in a suitable gap direction.
  - Alternatively, a second calibration adapted to deque orders.
