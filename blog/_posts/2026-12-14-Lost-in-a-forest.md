---
layout: explainer
title: Lost in a forest
kicker: Geometry · Puzzles
dek: You don't know where you are or which way you're facing. What's the shortest walk that is guaranteed to get you out?
math: true
scripts:
  - /assets/lost-in-forest/forest.js
---

<!--
  Writing cheatsheet (delete when done)
  - Placeholder paragraph: put {: .todo} on the line right after it.
  - Colour words to match figures: <em class="fail">fits inside</em>, <em class="escape">fits nowhere</em>
  - Sidenote: <span class="sidenote">...</span> inside a paragraph.
  - Maths (KaTeX): $$w(P) \ge 1$$ inline, or on its own line for display.
  - Section numbers: ## <span class="num">01</span>Heading
  - Interactive figure: {% raw %}{% include lost-in-forest/fig-circle.html %}{% endraw %}
-->

Opening hook. Set the scene: you wake up somewhere in a forest of known shape and size, but have no idea where you are or which way you're facing. Bellman asked for the walk that minimises the worst-case distance to the edge.
{: .todo}

This sentence is a sample of the body style. You can colour words to match the figures, such as a path that <em class="fail">fits inside the forest</em> or a path that <em class="escape">fits nowhere</em>, and write maths like $$w(P) \ge 1$$.
<span class="sidenote">A sidenote sits here. On wide screens it floats in the right margin; on phones it falls inline under the paragraph.</span>

<div class="keyidea" markdown="1">
<div class="label">The key idea</div>

A walk is guaranteed to get you out **exactly when** there is no way to place a copy of it, in any position and orientation, entirely inside the forest.
</div>

## <span class="num">01</span>A round forest

Introduce the circle of diameter 1. Ask the reader to guess the answer before playing with the figure.
{: .todo}

{% include lost-in-forest/fig-circle.html %}

Explain why bending never helps in a disk: a bent path of length L always fits somewhere a straight one doesn't.
{: .todo}

## <span class="num">02</span>An infinitely long strip

Now the forest is a strip of width 1. A straight path fails because you might walk parallel to the edges. Introduce the idea of a path's "width": the narrowest strip it fits in.
{: .todo}

{% include lost-in-forest/fig-strip.html %}

Walk through the V family and show that 60° is the best V (length $$4/\sqrt{3} \approx 2.309$$), then hint that curved paths do better.
{: .todo}

<figure>
  <img src="{{ site.baseurl }}/assets/lost-in-forest/v_scan.png" alt="Length needed for a V to escape a width-1 strip, against apex angle; minimum at 60 degrees, length 2.309">
  <figcaption><b>Figure 3.</b> Static figures from the Python scripts drop in like this. Every V that escapes a width-1 strip; the best is the equilateral one.</figcaption>
</figure>

## <span class="num">03</span>A triangular forest

Equilateral triangle of side 1. The surprise: a zigzag beats the straight line (Besicovitch).
{: .todo}

<figure class="wide">
  <img src="{{ site.baseurl }}/assets/lost-in-forest/intuition.png" alt="Three rows of panels comparing escape paths for a circle, a strip and an equilateral triangle">
  <figcaption><b>Figure 4.</b> Wide figures break out of the text column. Placeholder caption.</figcaption>
</figure>

## <span class="num">04</span>What we know

Short wrap-up, then the table of known answers.
{: .todo}

<!-- TODO: double-check these values against the references before publishing. -->

| Forest | Shortest escape path | Length | Who |
|---|---|--:|---|
| Disk, diameter 1 | straight segment | 1 | — |
| Strip, width 1 | Zalgaller's curve | ≈ 2.278 | Zalgaller (1961) |
| Equilateral triangle, side 1 | zigzag | √(27/28) ≈ 0.982 | Besicovitch (1965) |

## References

1. R. Bellman (1956). Minimization problem. *Bull. AMS* 62, 270.
2. S. W. Finch & J. E. Wetzel (2004). Lost in a forest. *Amer. Math. Monthly* 111, 645–654.
{: .refs}
