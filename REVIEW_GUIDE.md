# Reviewer's guide: Theorem A (thin triangles escape like strips)

Thank you for reading this. The proof is in **`proof_thin_triangles.md`**; section numbers (§) below refer to it.
It adapts Temerev–Doria, *Bellman's problem for the golden gnomon*, arXiv 2607.24483 ("T–D"), which you will want
open alongside. Lemma and equation numbers such as "T–D Lemma A.9" or "(A.15)" refer to that paper.

**Claim.** Let T be a triangle whose longest side has end angles α, β, and let w be its minimum width. If

> α + β ≤ 2ψ (≈ 55.11°) and max(α, β) ≤ 2φ (≈ 33.24°),

then the shortest escape path has length ζ·w (ζ = 2.27829…, Zalgaller's strip constant), and Zalgaller's strip curve
scaled by w attains it.

**What I'd most like from you.** Tell me whether each item in §A below is correct, and flag anything else that looks
wrong. A short verdict per item is ideal: ✔ / ✘ / unsure, plus a note. The items are ranked by how much I worry
about them. §B lists what a computer has checked, so you can spend less time there. §C covers secondary claims that
are not part of the theorem.

---

## A. Points to check (highest priority first)

### A1. The frame and orientation bookkeeping in the non-convex case (§6, last two bullets; §7 table rows "Ledger frame", "Lemma A.10")
- **Why I worry.** T–D's gnomon is symmetric, and T–D reflect freely: in the gap line, left ↔ right, and by time
  reversal. Our triangle is scalene, and I replaced each reflection by the pairing T(α, β) ↔ T(β, α). This is the
  step most likely to hide a slip.
- **Conventions.**
  - The gap is the lower support line, with outward normal −90°. The atom of the source measure points along −90°.
  - The complementary hull chain is traversed CCW, so it starts at the **right** gap endpoint, goes over the top,
    and ends at the left one.
  - The corner atoms are Z_q at direction 90° − β (the outward normal of the right arm) and Z_p at 90° + α (the
    left arm).
- **Please check.**
  1. In the angular walk (§4), Z_q precedes Z_p, and both lie between the B-arc and A-arc blocks.
  2. The contact that supports direction 90° − β is the right-arm support contact. It comes from the
     *right-arm-supporting* placement of §6, which I reduce to the left-arm placement for T(β, α).
  3. T–D's sweep needs F (the chain start) to be the temporally earlier gap endpoint, t(F) < t(T). When the right
     endpoint is the later one, I reflect the whole configuration (σ: x ↦ −x, giving T(β, α)). Confirm that after
     this reflection both anchors still satisfy (A.16) F < Z₁ ≤ M ≤ Z₂ < T in fan order and (A.17)
     t(F) < t(Z₁), t(Z₂) < t(T).
  4. The prefix and suffix that the sweep produces are exactly the migrations P (a prefix of sector 𝒜 = A-window ∪
     B-arc) and S (a suffix of sector ℬ = A-arc ∪ B-window) handled by Lemma 5.1.

### A2. The window-block estimate (§4, "Window blocks")
- **The claim.** In the end block at B, |R| is non-increasing. This rests on g(θ) = R(θ)·u_θ ≥ 0.
- **Please check.**
  1. R(θ) = K + c·u_θ^⊥ on each piece. So g = K·u_θ is a sinusoid on each piece.
  2. **The left end.** At θ = 180° + φ − β the state is the final unit tangent (−sin φ, −cos φ). That is, nothing
     between the end of the A-arc block (180° − φ) and the start of the B-window changes R. This uses β ≤ 2φ.
  3. **The stretch below 180°.** On [180° + φ − β, 180°] the formula is a *single* sinusoid. The q-pieces start at
     the left end; the p-pieces start at 180° + φ + α > 180°. The q-pieces end at 270° − 2ψ − β ≥ 181.65°, so no
     breakpoint falls inside.
  4. The positivity argument for θ ≥ 180° needs hi_p − θ < 90°. The block length is 18.27° + α + β ≤ 73.4°.
  5. A sinusoid on an interval shorter than 180° that is ≥ 0 at both ends is ≥ 0 throughout.
  6. The start block at A follows by time reversal plus reflection, which maps the walk of T(α, β) to that of
     T(β, α). This was checked numerically to 1e-12; please check the algebra in Lemma 5.1, group 3.

### A3. The corner condition (§4, "Corner")
- **Please verify** the state before the corner, d₁ = (−cos 2ψ, sin 2ψ), the intermediate state
  X = d₁ − qμ·u_{90°−β}, and the identity giving |X| ≤ 1 ⇔ α + β ≤ 2ψ.
- The trigonometric identity is checked in Lean (`corner_identity`, `corner_state`). What is *not* machine-checked
  is that these are the right states, in the right removal order (q-piece first).
- Also confirm d₂ = (−cos 2ψ, −sin 2ψ) after the corner, using μ = 2 sin 2ψ.

### A4. Lemma 5.1, the ledger with migrations (§5)
1. **Group 1.** The scalar mass of 𝒜 is (1 + p + q)·W ≤ 0.679 < 1, with W = π/2 − φ − 2ψ and
   p + q = cos((α−β)/2)/cos((α+β)/2) ≤ sec ψ.
2. **Group 2.** With P a prefix of 𝒜, each middle state coincides with an unmigrated state of the walk. Check the
   case where the state falls in the middle of 𝒜∖P.
3. **Group 3.** The reversal-plus-reflection reduction. Also check that the half-atoms are placed correctly; the
   split is f = ½ throughout.
4. **Simultaneous migrations.** When there is both a prefix and a suffix, the three groups cover disjoint stretches
   of the walk.

### A5. The convex case (§4, "Consequence")
- **The claim.** For a convex standard path traversed CCW, with the atom on the gap normal split equally between
  the two gap endpoints, the ledger states are a subset of the angular-walk states.
- **Please check:**
  - ties at exposed edges;
  - that the start vertex's normal cone begins exactly at the gap normal;
  - the CW case, which reduces to T(β, α) by reflection.

### A6. The placement and outer-order exclusion (§6, "Placements" and "[C] Outer-order exclusion")
- The numbers themselves are machine-checked (§B). What I want checked is that **the inequality system is the right
  one**:
  - F, T are on y = 0;
  - B = (y_B cot α, y_B) is on the left arm and D = (c_T − y_D cot β, y_D) is on the right arm, with
    0 ≤ y_B, y_D ≤ h;
  - M is at height h;
  - x_F ≥ 0 and x_M ≥ h cot α, because the path lies right of the supporting left arm;
  - h < ζ/(1+√2) ≤ 0.95, from the two-gap estimate.
- **The clearance argument** that the right arm must be crossed (T–D §A.3) uses r(B) = c_T(1 − y_B) > 0, which needs
  h < w = 1.
- **Coincident labels** (for example B = F at a base corner): T–D order such labels on the adjacent outer side.
  Zero-length chords do not break the chain bound, but please confirm that no case is lost.
- **The 14 exceptional orders.** They are the orders of F, B, M, D, T with F ≺ M ≺ T in which B or D lies outside
  (F, T). I confirmed that the 14 hard-coded in `lean/LeanCert/Data.lean` are exactly these. You may want to
  re-derive the list by hand.

### A7. Results imported from T–D "verbatim" (§7 table)
- **Please spot-check** that none of these uses the triangle's shape or its symmetry:
  - Prop. A.1 (polygonal reduction);
  - Lemma A.4 (outer cap) and Lemma A.5 (two-gap estimate, (1+√2)h);
  - Theorem A.6 (Λ-configuration);
  - Lemma A.7.
- The escape class for a scalene triangle is still monotone under hull inclusion, which is what Lemma A.5 needs.

### A8. Calibration set-up (§2) and the identities (§0)
1. The escape criterion carries the weights (sin(α+β), sin β, sin α) on the normals (t, t+π+α, t+π−β), with offset
   sin(α+β) under w = 1. This needs the orientation convention to match: angle α at the left end, β at the right.
2. The source measure has density 1 on the two arc ranges plus an atom μ = 2 sin 2ψ at −90°. Its total mass is ζ.
3. (I1) sin 2ψ = tan φ + tan ψ and (I2) cos 2ψ = 2 sin φ are both equivalent to Zalgaller's cubic
   8s³ − 4s² − 10s + 3 = 0 with s = sin φ. This is checked in Lean given the cubic. Please confirm that sin φ, as
   defined, is the root in (0, ½).

---

## B. What is machine-checked (lower priority)

All of this is in `lean/` (Lean 4, Mathlib), with no `sorry`. Build instructions are in `lean/README.md`.

| Statement | Lean name | Axioms |
|---|---|---|
| Outer-order exclusion in k-space: for all real kL, kR ≥ 1.52 with kL·kR − 1 ≥ 0.69(kL + kR), all z with h ≤ 0.95, and all 14 orders, the chain is longer than 2.29 | `five_point_exclusion_kernel` (`Kernel.lean`) | standard only (kernel `decide`, about 17 min, ≤ 10 GB) |
| the same, fast | `five_point_exclusion` (`Main.lean`) | standard + `native_decide` |
| (I1), (I2) from the cubic; corner identity; corner state; sum-to-product | `Identities.lean` | standard |
| T–D A.2 deque order; remaining sets are intervals; no valley; unimodal times; three phases (A.15) for every gap position; T–D A.9 anchored sweep | `Order.lean` | standard |

**What to look at here, if anything: whether the formal statements say what the paper needs.** In particular:
- `chain`, `Dom` and `P` in `Basic.lean` model the five-point configuration of A6.
- The k-region contains the angle region: cot 2φ = 1.5260 ≥ 1.52 and cot 2ψ = 0.6973 ≥ 0.69.
- 2.29 > ζ, and 0.95 ≥ 2.29/(1+√2) = 0.9486.
- In `Order.lean`, chords are modelled as crossing iff exactly one endpoint of one chord lies strictly between the
  endpoints of the other, in a linear labelling of the hull cycle. Hull vertices are labelled starting from the
  path's first vertex. Is that a faithful model of "simple path through points in convex position"?

Not formalised: Prop. A.1, Lemmas A.4/A.5, Theorem A.6, the calibration over arbitrary polygonal paths, and the
four numeric facts just listed.

---

## C. Secondary claims (not needed for Theorem A, but stated in the notes)

1. **Sharpness.** `proof_thin_triangles.md` says both constraints are sharp.
   - The evidence is numerical: corner_test.py, onset_scan.py, and the ledger exceeding 1 just outside the region.
   - There is also a first-order perturbation heuristic: corner truncation with dual price μ, and an arc-to-chord
     saving ∝ δ³.
   - None of this is a rigorous proof that Zalgaller's curve is beaten outside the region. Please tell me if the
     wording overclaims.
2. **Novelty.** As of December 2026 I found no proof covering scalene triangles, and the T–D isosceles numerics
   observe the 27.6° switch without explaining it. A quick literature check from you would be valuable:
   - Deng's triangle atlas, arXiv 2608.01393;
   - any later version of T–D;
   - anything citing either.
   See `literature_notes.md`.

---

## D. Practicalities

- **Reading order.** §0 → §2 → §4 → §5 → §6 → §7 of `proof_thin_triangles.md`, with T–D §3–§5 and Appendix A beside
  it.
- **Background notes.** `thin_triangle_notes.md` covers the numerics and how the region was found.
  `literature_notes.md` covers the state of the field.
- **Re-running the computations.** Use Python ≥ 3.10 with numpy, scipy, cvxpy and mpmath (the repo's `.venv`).
  - `calibration.py` checks tightness on Zalgaller's curve;
  - `certify_fivepoint.py` is the angle-space certificate, about 15 s;
  - `cert_kspace.py` produces the k-space certificate used by Lean;
  - `lean/gen_data.py` and `lean/gen_kernel.py` regenerate the Lean data.
- **Feedback.** Notes keyed to item numbers (A1–A8, B, C1–C2) are easiest to act on.
