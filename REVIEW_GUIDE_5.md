# Reviewer's guide, round 5: Theorem T′ (isosceles trapezoid family)

Shared copy: https://claude.ai/artifact/94sdR4GKijUQ2xoqAhxkEK (same text). 2026-12-14.

## What is claimed and what to read

Round 5 covers one claim, **Theorem T′**: every isosceles trapezoid of minimum width 1 with base 3 ≤ b ≤ 3.9 and
top 0.3 ≤ l ≤ b − 1.6 has E(K) = ζ = 2.27829, attained by Zalgaller's curve. With the earlier Corollary G
(b ≥ 3.833), every isosceles trapezoid with b ≥ 3 and 0.3 ≤ l ≤ b − 1.6 has E = ζ.

**How it relates to Theorem T.** Theorem T (round 3, passed) proved E = ζ at 19 individual trapezoids. Theorem T′
uses exactly the same proof, but runs both certificates over boxes of parameters (b, l) instead of at points, so it
covers a two-parameter region. The mathematical content new in this round is only how the certificates are made
valid on a whole box. Everything else was reviewed in round 3.

**Setting.** The trapezoid has base [0, b] on y = 0 and its top, of length l, centred on y = 1, so the legs have
horizontal run x₁ = x_r = (b − l)/2 ≥ 0.8. It is the intersection of its width strip with its leg triangle T₁ of
height H₁ = b/(b − l).

**Proof outline** (end of §13 of `proof_thin_triangles.md`, the paragraph "Theorem T′"):

1. **Elementary parts.** The minimum width is 1 (the width across a leg is b/√(1 + x₁²) > 1). Lemma L handles low
   convex paths: length ≥ 2 + l ≥ 2.3 when x₁ ≥ 1, and ≥ b ≥ 3 otherwise. Both base angles are acute.
2. **Non-convex paths** (`scripts/polygons/region_nc_cert.py`). Lemma NC's linear constraints G1, G2 are relaxed to
   box-extreme rational coefficients, valid because every y and h is ≥ 0. One exact certificate per visiting order
   then covers the box: 162 boxes, 840 orders each, worst bound 2.2788 > ζ.
3. **Convex paths** (`scripts/polygons/region_d_cert.py`). The interval certificate of Lemmas D and P
   (`lemma_d_cert.py`) is run with b, l and x₁ as arb balls: 201 boxes.

**Files:** `proof_thin_triangles.md` §13 (Lemmas L, D, P, NC, Theorems T and T′);
`scripts/polygons/region_nc_cert.py`, `region_d_cert.py`, and the point versions `nonconvex_cert.py`,
`lemma_d_cert.py`; logs in `results/logs/region_*.log`; `REVIEW_NOTES_3.md` for the round-3 findings on the point
version.

**Reporting:** please write findings to `REVIEW_NOTES_5.md` in the repo root, one entry per item below, each marked
✔ (checked), ✘ (error) or ? (unclear), with file and line references where possible.

## What to check, most worrying first

**R1. The convex box certificate is valid on a whole box (`region_d_cert.py`, `lemma_d_cert.py`).** This is the step
I am least sure of. The point certificate from round 3 is re-run with b, l and x₁ as balls. Please check:

- that every quantity the certificate uses is computed from those balls, so each bound holds for every trapezoid in
  the box (no float value taken at the box centre, no ball dropped);
- the two rewrites made to keep balls narrow: the leg-triangle weights in closed form (1/H₁ = (b − l)/b,
  p₁/H₁ = √(1 + x₁²)/b, q₁/H₁ = √(1 + x_r²)/b, κ = l/b), and each δ computed as the shorter of Σ_remaining and
  −Σ_passed (`lemma_d_cert.py`, near line 168). The second is valid only because the two sums are equal for every
  true parameter value; please confirm that;
- that treating x₁ and x_r as independent balls, and passing b − l as its own ball, only enlarges the set covered;
- that the Lemma P transition zones and their fallback cells are recomputed per box, not reused from a point run.

**R2. The non-convex relaxation (`region_nc_cert.py`, `cons_box`).** On a box [b₀, b₁] × [l₀, l₁], G1 and G2 are
replaced by

- G1′: (x_R − x_L) + x₁^max y_L + x_r^max y_R ≥ b₀,
- G2′: (b − l)^max h + (x_R′ − x_L′) − x₁^min y_R′ − x_r^min y_L′ ≥ b₀.

Check that every trapezoid in the box satisfies G1′ and G2′ whenever it satisfies G1 and G2 (signs of y, h and of
each coefficient), and that the code's monkeypatch of `N.constraints` really replaces the constraints `certify()`
uses.

**R3. Region coverage.** The region is 3 ≤ b ≤ 3.9, 0.3 ≤ l ≤ b − 1.6. Check that the initial grid together with
`inside()` and the four-way splits covers every point, including the slanted edge l = b − 1.6. Boxes that stick out
of the region are certified too; that is harmless only if each certificate's argument holds outside the region as
well (for example x₁ slightly below 0.8).

**R4. The elementary parts.** Minimum width 1 (b/√(1 + x₁²) > 1 on the region); Lemma L's bound in both cases
x₁ ≥ 1 and x₁ < 1; acute base angles; and h < ζ/(1 + √2) < 1 for Lemma NC's placements.

**R5. The link to Corollary G.** The claim that, together with Corollary G (b ≥ 3.833), every isosceles trapezoid
with b ≥ 3 and 0.3 ≤ l ≤ b − 1.6 has E = ζ. Check that Corollary G really applies to every such trapezoid with
b ≥ 3.833, and that no gap is left at b = 3.9.

## What the computer checks

Two box certificates back Theorem T′. Neither is in Lean; the round-3 Lean development covers only the 19 points of
Theorem T.

| Check | Arithmetic | Result | Runtime | Rerun (from the repo root) |
| --- | --- | --- | --- | --- |
| Non-convex paths | exact rationals | 162 boxes, all 840 orders, worst bound 2.2788 > ζ | about 6 min | `python scripts/polygons/region_nc_cert.py 0.1 0.0125` |
| Convex paths (not low) | arb balls | 201 boxes certified (h = 0.01, K = 60) | about 1 min | `python scripts/polygons/region_d_cert.py 0.1 0.0125 0.01 60` |
| Point version, unchanged by the box rewrites | arb balls | 19 of 19 trapezoids, same margins as round 3 | about 35 s | `python scripts/polygons/lemma_d_cert.py 0.004 150` |

The worst non-convex margin is small: 2.2788 against ζ = 2.27829. The log does not record which box attains it; the
smallest corner box (b, l) ∈ [3, 3.0125] × [0.3, 0.3125] alone gives 2.3276, so it is a larger, unsplit box. Please
identify that box and check it in particular.

**Negative controls.** These were run by hand, not by a script; please repeat them. Each must fail:

- convex boxes at b = 2.4, l = 1.5 and at b = 3.0, l = 1.8 (the ledger reaches c ≥ −1.24 there);
- a non-convex box at b = 2.4, l = 0.3 (bound 2.263 < ζ).

To run one, call `certify_box(((b0, b1, l0, l1), 0.01, 60))` from `region_d_cert.py`, or `box_job((b0, b1, l0, l1))`
from `region_nc_cert.py`, with `Fraction` endpoints.

## Questions outside the proof

- **Statement of scope.** Theorem T′ is limited to isosceles trapezoids with b ∈ [3, 3.9]. Floating-point maps
  suggest the method also works for some b in [2.6, 3) with tops near 0.5 to 1.1, but that is not certified. Is it
  clear in §13 that only the stated box region is claimed?
- **Combined statement.** Is "every isosceles trapezoid with b ≥ 3, 0.3 ≤ l ≤ b − 1.6 has E = ζ" worded so that it
  reads as Theorem T′ plus Corollary G, not as something new?
- **What a reader might expect but is not done.** The asymmetric (three-parameter) family and Lean versions of the
  box certificates. Should the write-up say more about either?
