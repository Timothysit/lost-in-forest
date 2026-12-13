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
  **{α + β ≤ 2ψ} ∩ {β ≤ θ₂}**, with θ₂ ≈ 33.5° (onset between 34° and 35° in b, gentle, roughly cubic).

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
2. **Arc / endpoint cones.**
   - On each arc, the opposite endpoint's normal cone must contain the interval [t+π−β, t+π+α].
   - The measured margin is about 33.7° on one side and 55° on the other, giving the condition max(α, β) ≤ θ₂.
   - Violating it gives only higher-order gains, which matches the gentle onset.
   - **To do:** derive θ₂ exactly from Zalgaller's construction. The candidates are 33.3° (if the endpoint cone
     is 90° + φ) and 33.7° (measured).

## Conjecture A
E(T) = ζ · minwidth(T) **iff** α + β ≤ 2ψ and max(α, β) ≤ θ₂, where α, β are the angles at the ends of the
longest side.

## Next steps
1. Compute Zalgaller's curve exactly (closed form) to fix θ₂, and confirm the arc mechanism is the true boundary
   by a dense seed-only scan in β.
2. Lower bound inside the region. Approach: adapt the balanced calibration of Temerev–Doria. Inside the region the
   triangle constraints near the tight set coincide with the strip constraints, so a strip calibration
   (Zalgaller / Adhikari–Pitman) should transfer. The hard part is the global "rigidity" step that rules out far-away
   competitors.
3. Certified two-sided numerics (Keller-style) at a few interior triangles, as evidence.
