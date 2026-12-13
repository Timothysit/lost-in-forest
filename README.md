# Lost in a forest: thin triangles escape like strips

*Work in progress.*

## About this project

<!-- Timothy: your layman intro goes here (your experience, and what you think has been done, in simple terms). -->

*(Intro to be written.)*

## Status

The write-up is [paper/main.pdf](paper/main.pdf). Section numbers below refer to it; the full working notes are in
[proof_thin_triangles.md](proof_thin_triangles.md).

| | Work | Status | Where |
|---|---|---|---|
| ✅ | **Main theorem.** A triangle whose longest side has end angles α, β with α + β ≤ 55.11° and max(α, β) ≤ 33.24° has escape length exactly ζ·w (w = minimum width, ζ = 2.27829…), and Zalgaller's strip curve is optimal. First exact solutions for scalene triangles. | Proved | [Paper](paper/main.pdf) §2–4 |
| ✅ | **Sharpness.** Neither condition can be relaxed: just outside either one, a shorter escape path exists. | Proved; one estimate certified in interval arithmetic | [Paper](paper/main.pdf) §5 |
| ✅ | **Computer-checked steps.** Lean 4 proofs of the five-point exclusion (kernel-checked, standard axioms only), the constants, the identities, the order-theoretic lemmas and the Λ-configuration lemma; interval-arithmetic certificate for the corner estimate. | Done | [lean/](lean/), [Paper](paper/main.pdf) App. A |
| ✅ | **Independent review.** Two rounds of review of the proof by Gemini 4 Neon; all points resolved. | Done | [Round 1](REVIEW_NOTES.md), [Round 2](REVIEW_NOTES_2.md) |
| ✅ | **Novelty check.** Literature and arXiv search, including Finch–Wetzel (2004): no earlier exact result for scalene triangles, or for isosceles triangles with base angle below 36°. Credits Gibbs (2016) for the numerical conjecture in the isosceles case. | Done | [NOVELTY.md](NOVELTY.md) |
| ✅ | **General convex regions.** A sufficient condition for E = ζ·w, a test that proves E < ζ·w for polygons, and a map of trapezoids. | Partial results | [Paper](paper/main.pdf) §6 |
| ✅ | **Beyond the corner threshold.** Certified shorter escape paths for isosceles triangles past the threshold, and a conjecture about thin trapezoids. | Numerical certificates; conjecture open | [Paper](paper/main.pdf) §7 |
| 🚧 | **Blog post.** A layman introduction to the problem and more about my experience doing this. | Planned | — |
| 🚧 | **Next technical step.** Prove the trapezoid conjecture: the missing piece is a lower bound for escape paths that are low over the line joining their two ends. | Next | [Paper](paper/main.pdf) §7–8 |
