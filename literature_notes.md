# Literature notes: Bellman's lost-in-a-forest problem (state as of Dec 2026)

PDFs were read from arXiv; most are recent preprints (unrefereed). E(K) = shortest escape length.
Escape test used everywhere: a path escapes iff no congruent copy of it fits in int K. For a triangle with
base angles a, b this reduces to one support-function inequality:
`sin b·h(t+π+a) + sin a·h(t+π−b) + sin(a+b)·h(t) ≥ sin a·sin b` for all t.

## Exact, proved
- Disk; strip (Zalgaller, ζ = 2.27829164144); "fat" shapes (answer = diameter: square, regular n≥4, many
  rectangles, sectors ≥60°); long rectangles (scaled strip answer).
- Equilateral triangle: Besicovitch zigzag √(27/28) (Coulton–Movshovich 2006). Canel 2609.31352 still calls it
  open, but cites no source more recent than 2004.
- Isosceles, base angle in [45°, 60°]: Besicovitch zee (Movshovich–Wetzel 2011, Movshovich 2012).
- **Golden gnomon** (isosceles, 36° base angles): C = 1.282676025459..., a 7-piece path made of segments and
  circular arcs ("Tunnel" type). Temerev–Doria 2607.24483. Proof method: "balanced support calibration" plus a
  rigidity argument; finite certificates checked in Lean 4 (github.com/atemerev/gnomon).
  The rigidity step is tuned to this one angle (it needs C < 1.29). Remark 4.6: the calibration engine works for
  any triangle, but the source measure and the rigidity step must be redone for each new angle.
  Their numerical continuation of the isosceles family (not proved):
  - Besicovitch zee down to ~42.29°;
  - Tunnel regime from 42.29° down to 27.6°;
  - below ~27.6° it merges tangentially into the scaled Zalgaller curve.

## Numerical only (no certificates)
- **Gibbs 2016, "Lost in an isosceles triangle" (viXra 1607.0015)**: a numerical phase diagram for isosceles
  triangles. Base angle < ~28.0° gives Zalgaller's caliper; 28.0–30.8° gives a truncated caliper (a short cut
  across the apex); then Tunnel, Trapezium, Besicovitch, and so on. This is the first numerical sighting of our
  thin-triangle regime (see NOVELTY.md).
- All triangles, 5° grid (Deng 2608.01393): polylines of at most 6 segments, local optimizer, results given only
  as pictures and a density plot (no tables).
- Quadrilaterals (Deng 2611.36757): rectangles, rhombi (bent paths beat strip/diagonal below 60°),
  parallelograms, trapezoids, non-convex shapes. Polylines only; orientations checked on a grid.
- Deng's TSPN framework (2412.10686, 2606.13987):
  - proved: discrete optima L*_m increase to L*, so each L*_m is a lower bound;
  - **never run to give a certified number for any open case**;
  - the "repair operator" needed for two-sided certificates is never constructed.
- Strip revisit (Deng 2607.18563): numerical reproduction of 2.27829, not an independent proof.

## Certified lower bounds (not tight)
- Isosceles triangle with tan β = 766/197 (β ≈ 75.58°): E ≥ 0.96716 (Deng 2609.04591), which gives a worm cover
  of area 0.257884. Gibbs's numerical path for this triangle suggests 0.257856.
- 30-60-90 triangle (Wichiramala–Panraksa 2606.14625):
  - E ≥ 1.0048 at their scaling, for simple arcs only; the true value lies in [1.0048, diameter 1.1031];
  - method: case tree over contact orders, a convex SOCP per case, repaired dual certificates;
  - code: github.com/chatchawanpan-dev/wetzel-triangle-computation.
- Keller 2609.21968: a quadrilateral K with E(K) ≥ 1, so convex Moser worm constant **0.239 ≤ α ≤ 0.24633**.
  - Fully verified in the Lean kernel (github.com/ethan-keller/moser-worm-improved-bounds).
  - The upper-bound proof is in effect a general certified lower-bound method for E of a convex polygon:
    support inequalities at finitely many orientations, a contact-order case tree, and an LP-found prefix-sum
    ledger.
  - This beats every triangle cover, so triangles no longer matter for the Moser upper bound.

## Explicitly open (as stated in the papers)
- Isosceles triangles below 45°, apart from 36°; every non-isosceles triangle (no proofs at all).
- Rigorous optimality for any quadrilateral beyond the fat/rectangle cases.
- 3D: the "any start" open variant and the closed variant starting from the origin ("not found", Deng 2606.13987).
- Computability (Canel 2609.31352): how to parameterize efficiently for convex forests; non-unique optima.
- Average-case (expected) escape distance: no recent paper touches it.

## Added 2026-12-13 (novelty check)
- Deng 2611.00569 (escape–covering duality, closed curves); Deng 2609.32931 (closed escape path of smallest
  diameter, the dual of Lebesgue's universal cover); Treeby–Wang 2601.21867 (balls: a straight line minimises the
  *expected* escape time, so the average-case variant is no longer untouched for balls); 2610.19585 (shortest 3-D
  open curve of unit width, Lean plus interval arithmetic); Ognissanti 2612.07404 and Khandhawit 2612.00211 (worm
  problem). None of these touches triangles.

## Sociology
Almost all of this was produced Jun–Nov 2026 with heavy AI assistance (Claude, GPT, Lean). The area is moving
fast, so expect overlap within weeks.

## Search for new ideas (2026-12-15)
- Deng, "Promotion and Extension of General Escape-Covering Duality Relationship", arXiv 2611.00569: general
  escape/cover duality; its finite complete test family (Thms 3.1, 3.5) is translation-only (our per-rotation escape
  criterion); rotations are discretised, giving E >= zeta - delta type bounds, not equality.
- Deng, "Closed escape path of smallest diameter in forest", arXiv 2609.32931: diameter analogue, dual to Lebesgue's
  covering problem; certified bounds via TSPN / mixed-integer SOCP.
- Ognissanti, "Unit arcs with prescribed chord", arXiv 2612.07404: worm problem split by chord t; monotonicity
  H(t)/(1+t)^2 down, H(t)/(1-t)^2 up. Analogue: chord-parametrised escape length E(K, t) (our Lemma L is one case).
- Khandhawit, "Minimum-area convex hulls of three objects and Moser's worm problem", arXiv 2612.00211: exact results by
  reducing to angular minimisation via widths and mixed area, then supporting-line equality conditions (no measures).
- Panraksa–Wetzel–Wichiramala (2007): covering all n-segment unit arcs does not imply covering all arcs (Gerriets–Poole
  question); witness-point/finite-chain arguments can only work with slack.
- Jung–Yoon–Ahn–Tokuyama, arXiv 2211.14807: covers under translation + discrete rotations (side topic).
- No exact escape or arc-cover results for parallelograms found.
Ideas: (1) certified lower bound E >= zeta - delta (Keller/Deng style) + stability near zeta + strict local optimality
of Zalgaller's curve => E = zeta for long parallelograms; (2) strip problem with an exception window; (3) E(K, t);
(4) width/mixed-area reformulation of the parallelogram disjunction.
