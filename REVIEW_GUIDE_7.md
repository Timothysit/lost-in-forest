# Reviewer's guide, round 7: Proposition S″ and Theorems Q, Q′ (parallelograms)

Shared copy: https://claude.ai/artifact/WiPSLDKw11xPaYm73VF5ZQ (same text). 2026-12-15.

## What is claimed and what to read

Round 7 covers three results. The parallelogram theorems use a new method and need the most care; Proposition S″
reuses the round-4 escape certificate.

**Theorem Q.** The parallelograms K(50°, 2.8) and K(60°, 2.0) of minimum width 1 (slant θ, base length L) have
E(K) = ζ, attained by Zalgaller's curve. Neither contains a triangle of Theorem A or a 1 × 2.047 rectangle, so
Corollaries G and G′ do not apply.

**Theorem Q′.** Every parallelogram of minimum width 1 with 40° ≤ θ ≤ 80° and L ≥ L_low(θ) has E(K) = ζ, where L_low
is a step function (2.8, 2.6, 2.4, 2.2, 2.0, 2.2 on [40°, 42.5°), [42.5°, 47.5°), [47.5°, 55°), [55°, 67.5°),
[67.5°, 72.5°), [72.5°, 80°]). The new part is a band 0.4–0.6 wide in L below the Corollary G′ line
L = 2.047 + cot θ.

**Proposition S″.** For isosceles triangles with base angle g* + 0.01° ≤ g ≤ 30.8° (g* = 29.6246°), E < L(2g)·w: the
truncated caliper of Theorem P is not optimal past g*.

**The parallelogram method, in brief.** A shorter escape path cannot escape the width strip S (Zalgaller), so it fits
S on a nonempty open set U of rotations. For K = S ∩ S₂ a curve fits K at rotation ρ iff its hull width is < 1 across
S and < h₂ across S₂ at that rotation, so escape is a condition on the hull's width function alone. With
length ≥ per(hull) − diam(hull) and a 5° grid of support values, each set U gives a linear program; a branch and bound
over U ∩ grid, with every pruning bound certified by weak duality in ball arithmetic, shows no shorter path exists.

**Files:**

- Theorems Q, Q′: `proof_thin_triangles.md` §17 (from "Idea 1" on); `scripts/polygons/para_bnb.py`,
  `para_bnb_cert.py`, `para_region_cert.py`; logs `results/logs/para_bnb_cert.log`, `para_region_cert.log`,
  `para_region_map.log`.
- Proposition S″: `proof_thin_triangles.md` §15.8; `scripts/proof/phase2_ray_cert.py`;
  `results/logs/phase2_ray_cert.log`.

**Reporting:** please write findings to `REVIEW_NOTES_7.md` in the repo root, one entry per item, each marked ✔
(checked), ✘ (error) or ? (unclear), with file and line references where possible.

## Theorems Q and Q′: what to check, most worrying first

**Q1. The fit criterion.** K = S ∩ S₂ with non-parallel strips. The claim: a set fits int K after translation iff its
width across S is < 1 and across S₂ is < h₂, because the two strip conditions constrain independent linear functionals
of the translation. Please check this, and the orientation conventions in the code (S₂'s normal is 90° + θ for
K = [(0,0), (L,0), (L + cot θ, 1), (cot θ, 1)]; a rotated curve's width in direction n is w(n − ρ)).

**Q2. The length bound.** ℓ ≥ per(C) − diam(C) for an open curve with hull C (close it with its end chord; a closed
curve is at least the perimeter of its hull). Then on the grid:

- per(C) ≥ cos(Δ/2)·per(P), P the circumscribed polygon with grid normals: the touch points q_j ∈ C on the edges of P
  are in cyclic order and |q_j q_{j+1}| ≥ cos(Δ/2)(|q_j V| + |V q_{j+1}|) (the turn at V is Δ);
- per(P) = 2 tan(Δ/2) Σ h_j (valid because the h_j are the support values of C, so P's edge lengths are ≥ 0);
- diam(C) ≤ max_k W_k / cos(Δ/2), by sublinearity of the width.

**Q3. The normalisation and the branch and bound.** Rotating the curve so that a grid rotation lies in U (U nonempty
and open), then branching every grid rotation into "in U" (W ≤ 1 there and W ≥ h₂ at the S₂ direction) or "not in U"
(W ≥ 1). Is every curve covered by some leaf, and is "undecided ⇒ no constraint" a valid relaxation?

**Q4. The certificate (`para_bnb_cert.py`, `cert_lp`).** Weak duality with HiGHS multipliers clipped to their signs,
the residual r absorbed with the box |h_j| ≤ 5, all constants as arb balls, and ZETA_UP a rigorous upper bound. Please
check the sign conventions, the box argument (a curve shorter than ζ has diam < ζ; with the gauge h_0 = h_{N/4} = 0
every |h_j| < 2ζ), and the infeasibility test (a certified positive minimal violation s).

**Q5. The boxes of Theorem Q′ (`para_region_cert.py`, `BoxProblem`).** For a box of slants inside one grid cell,
W(90° + ρ + θ) ≥ h₂ is replaced by a(x₀)W_j + b(x₁)W_{j+1} ≥ L₀ sin t₀ (x the offset in the cell). This uses
W ≤ a(x)W_j + b(x)W_{j+1}, monotonicity of a and b, W ≥ 0, and sin increasing up to 80°. Please also check the
coverage: 510 + 7 top-up boxes for 45°–72.5° and 143 for the extension, from L_low up to the Corollary G′ line at each
cell's smaller θ.

**Q6. Use of Zalgaller's theorem** for curves that escape S (classical), and that h₂ = L sin θ ≥ 1 so the minimum
width of K is 1.

## Proposition S″: what to check

**S1. The cut curve and its length.** Chords of angle ε cut off both arc ends of the truncated caliper of T(g, g);
length L(2g) − 2(ε − 2 sin(ε/2)). Uses §15.1's length identity for s ≥ 2ψ and r₁, r₂ > 0 (checked per box).

**S2. The escape certificate's end identities after the cut (`phase2_ray_cert.py`, `intervals`).** The interval ends
move to t₁ + ε and 180° − t₁ − ε. The claimed exact zeros: at t₁ + ε with triple (u(t₁ + ε), B, B), and at
180° − t₁ − ε with (A + u(180° − t₁ − ε), A, A). The certificate also checks that each triple sums to 1 as a ball.
Please confirm both, and that past g* there is genuine slack where the old zero at 180° − t₁ used to be.

**S3. The choice of ε.** ε = ½(g₀ − 2t₁(2g₀)) per box, rounded down to a dyadic. The certificate treats it as exact,
which it is, since the arb is built from the float. Please check that the shortened arcs stay non-empty and that
ε > 0 on every box.

**S4. Scope.** The strip (g*, g* + 0.01°) is not covered; the statement must not claim it.

## What the computer checks

None of the three results is in Lean.

| Check | Arithmetic | Result | Runtime | Rerun (from the repo root) |
| --- | --- | --- | --- | --- |
| Theorem Q, K(50°, 2.8) | LP + arb weak duality | 11 nodes, smallest bound 2.3601 | 1 s | `python scripts/polygons/para_bnb_cert.py 50 2.8 5` |
| Theorem Q, K(60°, 2.0) | same | 395 nodes, smallest bound 2.27874 (margin 4.5·10⁻⁴) | 22 s | `python scripts/polygons/para_bnb_cert.py 60 2.0 5` |
| Theorem Q′, main region | same, on boxes | 510 boxes + 7 top-up, no failures | about 11 min | `python scripts/polygons/para_region_cert.py region`, then `topup` |
| Theorem Q′, extension | same | 143 boxes, no failures | about 2 min | `python scripts/polygons/para_region_cert.py extend` |
| Proposition S″ | arb balls | 82 g-boxes, no failures | under 1 s | `python scripts/proof/phase2_ray_cert.py 29.6346 29.6746 0.005` and `... 29.6746 30.8 0.05` |

**Negative controls.**

- K(70°, 1.2), where E = 1.856 < ζ (the diagonal): the certificate leaves 21 unpruned leaves, so it is not certified,
  as required.
- K(40°, 2.4): the floating-point branch and bound does not close (leaf bound 2.227), consistent with the LP scan.
- Proposition S″: a cut 1.5 times too large fails on every box tested, and any cut at g = 29.0° or 29.4° (inside
  Theorem P's region) fails, as it must.

The LPs are solved with HiGHS (scipy); only the duality checks are rigorous, so a solver failure can only stop a node
from being pruned, never prune one wrongly.

## Questions outside the proofs

- **The conjecture E(K) = min(ζw, diam K).** §17 states it for parallelograms without a bent shortcut, from numerics
  and the analogy with the Jones–Schaer rectangle criterion. Is it worded clearly as a conjecture, and is the warning
  about Deng's thin rhombi (bent optima below both) prominent enough?
- **Novelty.** As far as we know there were no exact escape lengths for parallelograms beyond the rectangle case.
  Please flag any prior result.
- **The negative results in §16–§17** (kinked caliper, shoulder ansatz, the disjunctive-calibration obstruction): are
  the claims of impossibility stated with their exact scope, i.e. for that ansatz or that calibration, not in general?
