# Reviewer's guide, round 3: thin trapezoids (Theorem T)

Shared copy: https://claude.ai/artifact/FY9iuh4pSLpVJWYH1Fd2df (same text). 2026-12-14.

## What is claimed and what to read

Round 3 covers one new claim, **Theorem T**: for 19 specific trapezoids of width 1, the shortest escape path has
length exactly ζ = 2.27829, and Zalgaller's curve achieves it. Rounds 1 and 2 reviewed Theorem A (thin triangles);
that material is out of scope here except where Theorem T borrows from it.

The trapezoid K has base b on y = 0, top of length l on y = 1, top-left corner at x₁. It is the intersection of its
width strip S with its leg triangle T₁ (base b, base angles a₁, b₁ with cot a₁ = x₁ and cot b₁ = x_r = b − x₁ − l,
height H₁ = b/(b − l)). The 19 parameter sets are listed in `results/logs/nonconvex_cert.log` (b from 2.5 to 3.9,
tops 0.3 to 1.5, x₁ given to 4 decimals). None of them is covered by the earlier Corollary G.

**Proof outline** (all in §13 of `proof_thin_triangles.md`, with the set-up in the last part of §12). A shorter
escape path would give a standard polygonal one (T–D Prop. A.1), and then:

1. **Convex, low over its chord** (height < 1 over the segment joining its ends): Lemma L, elementary,
   length ≥ 2 + l ≥ 2.3.
2. **Convex, not low:** the disjunctive calibration (each direction of Zalgaller's strip measure uses the strip
   inequality or the leg-triangle inequality), with the ledger bound |R| ≤ 1 proved by Lemma D, Lemma P and an
   interval-arithmetic certificate.
3. **Non-convex:** Lemma NC. A Λ-gap of height h < 0.944 forces leg-triangle escape at two placements; the shortest
   chain through seven witness points exceeds ζ in all 840 visiting orders, by an exact rational certificate.

**Files:** `proof_thin_triangles.md` §12 (last part) and §13; `scripts/polygons/lemma_d_cert.py`,
`scripts/polygons/nonconvex_cert.py` and their logs in `results/logs/`; for context, `REVIEW_NOTES.md` and
`REVIEW_NOTES_2.md` (the earlier rounds).

## What to check, most worrying first

The author's main worry is R1: the disjunctive set-up is new, unreviewed, and everything in the convex case rests
on it.

**R1. The disjunctive calibration (§12, last part; §13).**
- If the path's width across a source direction t is below 1, it fits in S at both rotations that put t on a width
  line. The claim is that it then escapes T₁ at both. Check the sliding argument: a copy inside int T₁ can be moved
  down inside T₁ (whose horizontal sections grow downwards) until it lies in int S ∩ int T₁ = int K.
- The T₁ inequality is Theorem A's escape criterion for a triangle of height H₁, divided by H₁ so that its
  right-hand side is 1. Integrating against the strip measure therefore gives total ζ whatever option each source
  takes.
- For paths that are not low over their chord, the gap atom stays on the strip. Every source whose width is below 1
  may use the "policy a" orientation (T₁'s base normal along t).
- The ledger framework of §4 (fan order, Abel summation, half-atoms at the chord ends) must hold unchanged when each
  source carries its own vector family.

**R2. Lemma NC (non-convex paths).**
- Do Lemmas A.5, A.6′ and A.7 apply to the escape class of K? The notes claim they need only monotonicity under hull
  inclusion.
- M lies on the support line opposite the gap, so y_M = h, and F ≺ M ≺ T.
- Derive G1 and G2 from the T₁ criterion at the two placements (gap on the base line, gap on the top line). Check the
  rational forms with κ = 1/(b − l) and H₁ = b/(b − l), and the signs in G2.
- WLOG x_T ≥ x_F by time reversal. The witness points are hull vertices, each visited once, so length ≥ chain. Also
  length ≥ (1+√2)h.

**R3. Lemma P (the two transition zones).**
- The decomposition R(θ) + Σ_W δ_s(θ) = V_W + e, with e = ∫ over D∖W of u(t + π).
- The bound |V_W|² ≤ 1 − (1/γ − 1)S², derived from N_e(μ) ≤ γμ via A ≥ S²/(2γ).
- The sign of R_e·e, and the final inequality Δ′ ≤ 2k(1 − γ).
- That only arc 2's strip antipodes change status in the zone. The code checks the other seven direction families;
  please check that this is the right list.

**R4. Lemma D and the circle zone.**
- The exact state R = u(ω(θ)), from 2 sin φ = cos 2ψ (shown equivalent to Zalgaller's cubic).
- The tangency windows: pattern "only t has passed" (or "only t remains"), δ = ±κ u(t) with κ = l/b,
  c = sin|t − t*| exactly, so N_win(μ) ≤ κ min(arcsin μ, η).
- Why it is enough to check N(μ) ≤ μ at the cell bounds (μ − κ arcsin μ is increasing).

**R5. Lemma L (low convex paths).** Elementary. Check the general form b + min(0, 1 − cot a₁) + min(0, 1 − cot b₁),
and that it exceeds ζ on all 19.

**R6. Assembly of Theorem T.**
- The upper bound: K lies in its width strip.
- T–D Prop. A.1 (reduction to standard paths) applied to K.
- The case split low/not-low and convex/non-convex covers every standard path.

**R7. The two certificate scripts** (details in the next section).

## What the computer checks, and what it does not

Two certificates carry Theorem T's computations. Neither is in Lean. Everything outside them is a hand argument and
needs a human check.

| Step | Checked by | Method | What it does not cover |
| --- | --- | --- | --- |
| Convex, not low: \|R\| ≤ 1 on the whole walk | `lemma_d_cert.py` | python-flint ball arithmetic (100 bits) on position and source cells | Lemma D, Lemma P, the window bound and the identity R = u(ω(θ)) are hand proofs; the script only checks their numeric hypotheses |
| Non-convex: chain > ζ in all 840 orders | `nonconvex_cert.py` | LP/SOCP duality certificates, verified in exact fractions | The derivation of the seven points and the constraints G1, G2 (Lemma NC) |
| Low convex paths | none (hand proof) | Lemma L | — |
| Imported general lemmas | earlier rounds, for triangles | T–D Prop. A.1, Lemmas A.5, A.7; Lemma A.6′ (also in Lean) | Whether they apply to K is R2 and R6 |

In `lemma_d_cert.py`, please look at:
- **The tie rule.** A rel value within 10⁻²⁵ of a cell end counts as equal. The notes argue that such ties are
  always genuinely equal closed-form numbers, and that a misjudged tie would only affect positions within 10⁻²⁵ of a
  cell end, which continuity covers. Is that argument sound?
- **Ambiguous cells.** A source cell may have several status patterns on a position cell; each pattern is counted
  at its own bound. Is this over-counting really safe in both the pointwise form and the prefix form?
- **The prefix form** used in the off zones: max over prefixes of ρ² + X_j² − 2ρL_j, at both ends of the ρ-ball.

In `nonconvex_cert.py`, please look at:
- **The residual argument.** If the chain is at most ζ̄, every coordinate is at most ζ̄ in size, so
  |ρ·v| ≤ |ρ|₁ζ̄.
- **Outward rounding.** ζ̄ and h̄ must be rounded up, and the lower bound for 1+√2 rounded down.

Both scripts have negative controls that fail as they should: two trapezoids that do not meet Lemma D's condition,
and a trapezoid with top 0.05 for the non-convex certificate.

## How to rerun the checks

Both certificates run in under a minute on 4 cores, from the repository root with the project's Python environment
(numpy, scipy, cvxpy, python-flint).

| Command | Expected last line | Time |
| --- | --- | --- |
| `python scripts/polygons/lemma_d_cert.py 0.004 150` | 19 of 19 trapezoids certified | about 35 s |
| `python scripts/polygons/nonconvex_cert.py` | 19 of 19 trapezoids: every non-convex escape path has length > zeta | about 40 s |

The committed outputs are `results/logs/lemma_d_cert.log` and `results/logs/nonconvex_cert.log`. The floating-point
precursors, `lemma_d_check.py` and `disjunctive_map.py`, produced the list of 19 and are not part of the proof.

## Out of scope, and how to report

Out of scope:
- Theorem A and its sharpness results (reviewed in rounds 1 and 2).
- The numerical parts of §11–12: the trapezoid map, the truncated-caliper competitors and Conjecture T for other
  trapezoids.
- The exploratory scripts `nonconvex_scan.py` and `nonconvex_calibration.py`. They only show why the strip measure
  alone cannot handle non-convex paths.

Please also say whether "Theorem T" overclaims anywhere. It is stated for exactly the 19 parameter sets in the log,
with x₁ as the 4-decimal numbers given, not for neighbourhoods of them.

Write findings to `REVIEW_NOTES_3.md` in the repository root, one entry per item (R1–R7):
- a verdict: ✔ checked, ✘ wrong, or ? unclear;
- for ✘, a severity: breaks Theorem T, fixable gap, or typo;
- for anything wrong or unclear, the line or equation in `proof_thin_triangles.md` or the script.
