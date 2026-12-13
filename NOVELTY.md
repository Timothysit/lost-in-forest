# Novelty check for Theorem A and Propositions S, C (2026-12-13)

**Verdict.** As far as can be determined, the results are new as proofs.
- The isosceles special case was *conjectured numerically* by Gibbs (2016), and observed again numerically by
  Temerev–Doria (2026). Both must be credited.
- The scalene region, the exact thresholds (2ψ for the corner, 2φ for the arc), the sharpness results, and the
  calibration/ledger mechanism have no antecedent found.

## What was searched
- **arXiv API, sorted by date, to 2026-12-13.** Queries: "lost in a forest", Bellman ∧ forest ∧ escape,
  "escape path" ∧ triangle, Zalgaller, broadworm, "worm problem", Bellman ∧ triangle ∧ escape.
- **Web search (extended mode).** Thin triangles and Zalgaller; small base angle; scalene and obtuse triangles;
  follow-ups to Temerev–Doria; December 2026 preprints.
- **Read in full or in the relevant parts.**
  - The 2026 papers: Temerev–Doria 2607.24483; Deng 2608.01393, 2606.13987, 2607.18563, 2609.04591, 2611.36757,
    2611.00569, 2609.32931; Canel 2609.31352; Keller 2609.21968; Wichiramala–Panraksa 2606.14625;
    Treeby–Wang 2601.21867; 2610.19585; 2612.07404; 2612.00211.
  - Gibbs, viXra 1607.0015 and 1606.0050.
  - Alexander–Wetzel–Wichiramala, arXiv 1907.06155.
  - The Wikipedia article.
- **Not read directly** (automated fetching refused; worth checking by hand via a library or JSTOR):
  - Finch–Wetzel, "Lost in a forest", Amer. Math. Monthly 111 (2004);
  - Ward, "Exploring the Bellman Forest Problem";
  - Movshovich, "Recent advances in the worm problem", Eur. J. Math. 11 (2025).

  All three predate Temerev–Doria, which cites the first and third. Its survey paragraph still says no exact answer
  below 45° was known (see below).

## Prior and concurrent work to cite, and how it relates

| Source | What it has | Relation to our results |
|---|---|---|
| **Gibbs 2016**, "Lost in an isosceles triangle", viXra 1607.0015 | Numerical phase diagram for isosceles triangles. "Phase 1: 0° < T < 28.0°, Zalgaller's Caliper"; "Phase 2: 28.0°–30.8°, Truncated Caliper", which takes "a short cut across the apex". | **The key antecedent.** Our isosceles case proves his Phase-1 conjecture with the exact threshold ψ = 27.555°. His Phase 2 is our corner-truncation mechanism. Not a proof, and isosceles only. |
| **Temerev–Doria 2026**, arXiv 2607.24483 | Exact golden gnomon (36°). Numerical continuation: the Tunnel branch "merges tangentially into the scaled Zalgaller curve near 27.6°". Survey: "We know of no previous proved exact answer for an isosceles triangle with base angle below 45°." | Our proof method generalises theirs (Remark 4.6). Their 27.6° is our ψ = 27.555°, now explained by a first-order identity. |
| **Deng 2026**, arXiv 2608.01393 | Numerical optimisation over all triangles on a 5° grid, polylines of ≤ 6 segments. "No … mathematical proof for arbitrary triangle … currently exists." | Numerical only; no thin-triangle threshold or claim. Confirms that the scalene case was open. |
| **Canel 2026**, arXiv 2609.31352 | Survey: "shapes that are sufficiently 'thin' … the problem is still mostly up in the air"; the only thin example solved is the long rectangle. | Confirms that thin triangles were open. |
| **Finch–Wetzel 2004** (via Wikipedia and the surveys) | Strip (Zalgaller); rectangles of height w with diameter ≥ 2.2783w have the strip path as optimum; fat shapes. | The long-rectangle case is the trivial "projection" argument, which fails for triangles because the width shrinks toward the apex. No triangle result attributed. |
| Movshovich–Wetzel 2011, Movshovich 2012 | Isosceles triangles with base angle in [45°, 60°] (Besicovitch zee). | Different regime. |
| Coulton–Movshovich 2006; Alexander–Wetzel–Wichiramala 2019 | Λ-configuration theorem. | We re-prove the standard-path case (Lemma A.6′, Lean). |

## What is new
1. **Theorem A.** E(T) = ζ·w exactly on the region {α + β ≤ 2ψ, max(α, β) ≤ 2φ}. This is the first proved
   optimum for any non-isosceles triangle, and the first for isosceles triangles with base angle below 36°. (Below
   45° only the gnomon was known.)
2. **Sharpness of both constraints** (Propositions S and C), including the arc threshold 2φ = 33.24°. That
   threshold does not appear in the isosceles case at all, since there max(α, β) = α ≤ ψ < 2φ, so no prior
   numerics could have seen it.
3. **The mechanism.** The calibration's corner ledger state X is exactly the first-order descent witness at the
   boundary α + β = 2ψ. The identities sin 2ψ = tan φ + tan ψ and cos 2ψ = 2 sin φ, both equivalent to
   Zalgaller's cubic, explain the constants.
4. **Formal and certified components.**
   - Lean: the five-point exclusion (kernel-only), the identities, the order lemmas, the Λ-lemma.
   - Interval-arithmetic certificate for Lemma C4.

## Caveats and recommendations
- **Re-check arXiv just before posting.** The area moved fast in Jun–Dec 2026, mostly with AI-assisted papers. A
  concurrent thin-triangle result is plausible, especially from Deng or from Temerev–Doria.
- **Read Finch–Wetzel 2004 directly** (JSTOR 4145038) to confirm it states no triangle result beyond the
  equilateral discussion. Every 2026 survey that cites it implies this.
- **Wording.** Present the isosceles case as "proving Gibbs's numerical conjecture (2016)", and call the corner
  threshold the analytic explanation of the transitions observed by Gibbs (≈ 28°) and Temerev–Doria (≈ 27.6°).

## Re-check, 2026-12-13 (before posting)
- arXiv API (sorted by date, entries since 2026-11-01) for "lost in a forest", Bellman ∧ forest, "escape path",
  Zalgaller, "worm problem", broadworm, Bellman ∧ triangle ∧ escape, "unit arcs" ∧ cover. New since the first check:
  Panraksa–Wichiramala, arXiv 2611.16204 (a trimmed 30° Wetzel sector covers unit arcs). It is a worm-cover result
  for a sector, with a method of the same family (support inequalities with vector coefficients summing to zero, and
  rational interval arithmetic), but it has no triangle or escape-length claim. Worth citing as related method work.
- Latest versions of the key preprints: T–D 2607.24483 still v1; Deng 2608.01393 v2 and 2611.36757 v1 (both
  numerical); Deng 2606.13987 is now v4 (2026-11-30): searched in full, mentions triangles only as future work and
  cites Gibbs for isosceles triangles. No thin-triangle result anywhere.
- Extended web search for exact or scalene thin-triangle solutions: nothing new.
- Verdict unchanged.

Reference details verified for paper/main.tex: Besicovitch 1965 (Math. Gaz. 49, 286–288), Coulton–Movshovich 2006
(Geom. Dedicata 123, 79–88), Movshovich–Wetzel 2011 (J. Combin. 2, 413–433), Movshovich 2012 (Geom. Dedicata 159,
99–107), Alexander–Wetzel–Wichiramala (title "The Λ-property of a simple arc"), Temerev–Doria (Alexander Temerev and
Alessio Doria), Deng (Zhipeng Deng; full titles).

**Finch–Wetzel 2004 read directly (2026-12-13, user-supplied JSTOR copy).** p. 650: "Nothing seems to be known
concerning the escape problem for nonequilateral triangles." Its rectangle section (p. 649) gives E = ζ for 1 × r
rectangles with r ≥ √(ζ² − 1) ≈ 2.0471, via the Jones–Schaer criterion (Univ. Calgary report 1970; Schaer–Wetzel,
Israel J. Math. 12 (1972)). That criterion is now used in Corollary G′, which moves 39 trapezoids of the §11 map from
"undecided" to E = ζ. Verdict unchanged: no prior triangle result.
