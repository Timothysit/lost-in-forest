# Reviewer's guide, round 6: Proposition S′ and Theorem T″

Shared copy: https://claude.ai/artifact/RfRJEwyUFRrLXeM7EAaG4K (same text). 2026-12-15.

## What is claimed and what to read

Round 6 covers two new results. Both reuse machinery that passed earlier rounds; what is new is listed in each
checklist.

**Proposition S′ (sharpness of Theorem P's boundary).** Let 2ψ ≤ s = α + β ≤ 2g* = 59.2491°, and let the larger angle
exceed 2t₁(s) by at most 1°: 2t₁ < β ≤ 2t₁ + 1°, α = s − β, where 2 sin t₁ = cos s. Then E(T(α, β)) < L(s)·w. So
Theorem P's formula fails just beyond its boundary max(α, β) = 2t₁, along the whole boundary. It is the analogue of
Proposition S (round 2) with φ replaced by t₁ and Zalgaller's curve by the tilted truncated caliper Γ.

**Theorem T″ (non-isosceles trapezoids).** Let K be a trapezoid of minimum width 1 with base b, top length l and leg
runs x₁ ≥ x_r (x₁ + l + x_r = b). If 3 ≤ b ≤ 3.8, l ≥ 0.3, x_r ≥ 0.8 and l + x_r ≥ 1.7, then E(K) = ζ. It is
Theorem T′ (round 5) with the box certificates run on 3-D boxes in (b, l, u), u = x₁ − (b − l)/2 ≥ 0 the top's offset.

**Files:**

- Proposition S′: `proof_thin_triangles.md` §15.6 (numerical motivation) and §15.7 (statement and proof);
  `scripts/proof/phase2_sharp_cert.py` with `results/logs/phase2_sharp_cert.log`;
  `scripts/exploration/phase2_chord_test.py` with its log. It reuses `scripts/proof/phase2_escape_cert.py` (round 4).
- Theorem T″: `proof_thin_triangles.md` §13, the paragraph "Theorem T″"; `scripts/polygons/asym_cert.py`; logs
  `results/logs/asym_map.log`, `asym_remap.log`, `asym_cert.log`. It reuses `lemma_d_cert.py` and `nonconvex_cert.py`
  (rounds 3 and 5).

**Reporting:** please write findings to `REVIEW_NOTES_6.md` in the repo root, one entry per item below, each marked
✔ (checked), ✘ (error) or ? (unclear), with file and line references where possible.

## Proposition S′: what to check, most worrying first

**S1. Γ escapes T outside Theorem P's region (step (E)).** The escape certificate of round 4 was written for Theorem
P's region; here it is run on a band just beyond it (0 < max(α, β) − 2t₁ ≤ 1°). Please check that every fact it
relies on still holds there: the six exact end identities, the two arc-window identities, r₁, r₂ > 0 (certified per
box), c ≥ 0 (the hand lemma needs only s ≥ 2ψ), and the order of the hull's normal cones (needs |d| < s and
t₁ < 90° − s).

**S2. Case 1 (the only case that uses β > 2t₁).** For t ∈ (t₁, t₁ + ε): h(t) = 1, t + π lies in B's cone so
h(t + π) = 0, and by balance F(t) − 1 = p h(t+π+α) + q h(t+π−β). With t + π − β = 180° − t₁ − δ and
δ ∈ (β − 2t₁ − ε, β − 2t₁), the gain lemma with φ → t₁ gives F(t) − 1 ≥ q tan t₁ sin(β − 2t₁ − ε) > 0. Please check
the gain lemma applies to Γ's end segment T₁′B (length tan t₁, outward normal 180° − t₁).

**S3. Case 2.** The width direction lies in (t₁ − α, t₁ − α + ε) ⊂ (−t₁, t₁), which needs ε < α and α < 2t₁. The
second comes from s ≤ 4t₁ (true for s ≤ 2g*). Then the width across A and B is sec t₁ cos θ > 1.

**S4. Case 3 (new: the corner point C of Proposition S is gone).** For θ ∈ (t₁ + β, t₁ + β + ε), θ lies in C₁'s
normal cone [90° − s, 90° + d] and θ + π in B's, so width(θ) = C₁·u_θ. The certificate checks both cone conditions
and C₁·u_θ − 1 ≥ 0.0407 on θ ∈ [t₁ + β, t₁ + β + 1°]. Please check that ε < β − 2t₁ ≤ 1° keeps θ inside the certified
range.

**S5. The ε-argument.** The chord changes h only on (t₁, t₁ + ε), by at most 1 − cos(ε/2), so the loss is
(1 + p + q)(1 − cos(ε/2)) = O(ε²), while each case's slack stays bounded below as ε shrinks. Is the choice
0 < ε < min(α, β − 2t₁), then ε small, airtight?

**S6. Band coverage and mirror (`phase2_sharp_cert.py`, `in_band`).** Check that the boxes cover the whole band for
both signs of d, and that Case 3 checked only on the boxes with β the larger angle (d ≤ 0) is enough by mirror
symmetry (Γ for T(β, α) is the mirror image of Γ for T(α, β)).

## Theorem T″: what to check, most worrying first

**T1. One ledger frame per trapezoid (`asym_cert.py`, `check`).** Each box is certified in whichever of the two mirror
frames passes. This relies on the round-3 note that any convex path can be time-reversed so that it runs CCW, which
the ledger of one fixed frame handles. Round 3 checked this for the 19 trapezoids of Theorem T, some off-centre;
please confirm it holds for a general off-centre trapezoid.

**T2. The convex certificate on 3-D boxes (`d_box`).** b, l, x₁, x_r and b − l are passed as independent balls. Please
check that every true tuple (b, l, x₁, x_r, b − l) of a box lies in the product of these balls, so treating them
independently only enlarges what is certified, and that `lemma_d_cert.py` uses x₁ and x_r only through these balls
(round 5 checked this for x₁ = x_r).

**T3. The non-convex relaxation (`cons_box`).** G1′ uses x₁^max and x_r^max with right-hand side b₀; G2′ uses
(b − l)^max, x₁^min and x_r^min. With every y and h ≥ 0, each true trapezoid's constraints imply these. Please check
the direction of each bound, now that x₁ and x_r move separately.

**T4. The elementary checks (`elementary`).** Lemma L's bound b + min(0, 1 − x₁) + min(0, 1 − x_r) is evaluated as the
minimum of its four linear branches b, (b + l)/2 + 1 − u, (b + l)/2 + 1 + u and 2 + l, each bounded below on the box.
Please check this identity (it uses x₁ + x_r = b − l) and the width and acute-angle checks.

**T5. Region coverage (`meets`, `split`).** The initial grid and the four inequalities: please check that every point
of the region lies in a certified box. A box is discarded only if one of the inequalities fails even at its most
favourable corner.

**T6. The tightest box.** The worst non-convex bound is 2.2800 against ζ = 2.27829, a margin of 0.0017. As in round 5
this is probably a coarse box; please identify it.

## What the computer checks

Neither result is in Lean. Proposition S′ uses the Lean lemma `gain_lemma` (stated for any angle) for Case 1.

| Check | Arithmetic | Result | Runtime | Rerun (from the repo root) |
| --- | --- | --- | --- | --- |
| S′: Γ escapes on the band, and Case 3 | arb balls | 214 boxes; Case 3 margin ≥ 0.0407 | under 1 s | `python scripts/proof/phase2_sharp_cert.py` |
| S′: chord test (illustration, not proof) | floating point | at g = 30.5° a 2° chord keeps escape and saves 3.5·10⁻⁶ | about 5 min | `python scripts/exploration/phase2_chord_test.py` |
| T″: region certificate | exact rationals + arb balls | 2031 boxes, no failures, worst non-convex bound 2.2800 | about 90 min (4 workers) | `python scripts/polygons/asym_cert.py cert` |
| T″: coarse map (how the region was chosen) | same | 593 of 2493 boxes pass without splitting | about 2 h | `python scripts/polygons/asym_cert.py map`, then `remap "elementary L"` |

**Negative controls.**

- S′: the escape certificate's own control (demanding F ≥ 1 + 10⁻⁴ must fail) carries over; please also confirm that
  Case 3's check fails if the θ-range is pushed past C₁'s cone.
- T″: a box just past x_r = 0.8 ((b, l, u) ≈ (3.5, 0.8, 0.6)) fails in the convex ledger, as it should. A box just past
  l + x_r = 1.7 ((3.5, 0.5, 0.4)) still passes, so that edge of the region is conservative, not the method's limit.

To run one T″ box: `check(((b0, b1, l0, l1, u0, u1), 0.01, 60))` from `asym_cert.py`, with `Fraction` endpoints.

## Questions outside the proofs

- **The claim about Gibbs's 30.8°.** §15.6 says that beyond 29.62° the optimum is not the truncated caliper, so
  Gibbs's reported phase boundary near 30.8° was a coarse numerical boundary. Proposition S′ proves the first part
  rigorously. Is the wording fair to Gibbs, and does it avoid claiming what the true optimum past 29.62° is (which is
  unknown)?
- **Sharpness of the other edges.** S′ covers only the boundary max(α, β) = 2t₁. Theorem P's other edges are s = 2ψ
  (where it meets Theorem A) and the isosceles endpoint g*. Is it clear that nothing more is claimed?
- **Scope of T″.** The region was chosen from a coarse map and is conservative along l + x_r = 1.7. Is it clear that
  the region is a sufficient condition and not the method's limit?
