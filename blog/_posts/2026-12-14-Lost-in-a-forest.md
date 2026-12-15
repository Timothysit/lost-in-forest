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
  - Sliding-walk figure: {% raw %}{% include lost-in-forest/fig-slide.html shape="rect" caption="..." %}{% endraw %}
-->

Imagine you wake up in the middle of a forest. There are trees in every direction, and they all look the same. There's no path, no sun to steer by, and no glimpse of the edge. You have **no idea where in the forest you are**, and **no idea which way you're facing**.

{% include lost-in-forest/fig-lost.html %}

You do know one thing: **the shape of the forest**. Perhaps you studied the map before you set out. Say the forest is a circle, one kilometre across. The map tells you what the forest looks like, but it can't tell you where you are in it.

So you plan a walk, something like "go 300 metres straight ahead, turn left by 60°, then go another 500 metres". You can't see the edge until you reach it, so the plan has to be fixed in advance and followed blindly. As soon as you step out of the trees you stop. You want a plan that is:

1. **Guaranteed** to get you out, wherever you started and whichever way you were facing.
2. **As short as possible**: of all the plans that are guaranteed to work, the one whose total length is smallest.

This is the *lost in a forest* problem, posed by Richard Bellman in 1956.
<span class="sidenote">Bellman also asked for the walk with the shortest <em>average</em> escape. Here we only care about the worst case: the walk must work every time.</span>
It sounds like a puzzle with a quick answer. As we'll see, for most shapes of forest nobody knows the answer.

<div class="keyidea" markdown="1">
<div class="label">The key idea</div>

A walk is guaranteed to get you out **exactly when** there is no way to place a copy of it, in any position and orientation, entirely inside the forest.
</div>

## <span class="num">01</span>A round forest

Start with the round forest, one kilometre across. Your first instinct is probably to pick a direction and walk in a straight line. In a circle that is actually a very good idea. The real question is: **how far do you need to walk to be sure you get out?**

Let's try a guess: half a kilometre, the radius of the forest. If you happen to wake up right in the centre, that's just enough. Whichever way you're facing, half a kilometre takes you to the edge.

{% include lost-in-forest/fig-slide.html shape="circle" caption="<b>Figure 2.</b> A straight walk in a round forest one kilometre across, slid to different starting points and then turned at the very edge. When the walk reaches the edge it turns <span class='escape'>blue</span>, and the dashed part is the bit of the walk that is already outside the forest. When it ends among the trees it is <span class='fail'>red</span>. Left: the radius gets you out from the centre, but not from everywhere. Right: the diameter always reaches the edge. Even in the closest call, starting right at the edge and heading through the centre, it ends exactly on the far side. Turn it any other way and more of it sticks out." %}

But you don't know that you're in the centre. The left of Figure 2 slides the same half-kilometre walk to other starting points. From some of them you still get out, but from others the walk runs out while you're still among the trees. A plan that only works sometimes isn't good enough.

So how long does the straight walk need to be? A bit of high-school geometry answers this. The longest straight line that fits inside a circle is a **diameter**. A straight walk that is even a hair longer than the diameter can't fit inside the forest, wherever you put it and whichever way you point it. That means it must cross the edge somewhere along the way. On the right of Figure 2, the one-kilometre walk slides through the same starting points, and wherever it goes a piece of it sticks out past the edge. Even in the closest call, starting right at the edge of the forest and heading through the centre, the walk reaches all the way to the far side. Turn it any other way and even more of it sticks out.
<span class="sidenote">Strictly speaking, a walk of exactly one diameter could line up with a diameter of the forest and end right on the far edge, touching it rather than crossing it. Walking a hair further settles it.</span>

Explain why bending never helps in a disk: a bent path of length L always fits somewhere a straight one doesn't.
{: .todo}

## <span class="num">02</span>A rectangular forest

Now suppose the forest is a rectangle, 1 km wide and 1.5 km long. The same trick works. The longest straight line that fits inside a rectangle is its **diagonal**, about 1.8 km here. A straight walk a hair longer than the diagonal can't fit inside the forest anywhere, so it always gets you out.

{% include lost-in-forest/fig-slide.html shape="rect" caption="<b>Figure 3.</b> The same straight walk in a rectangular forest, 1 km by 1.5 km, slid to different starting points and then turned in a corner. Left: walking the length of the long side gets you out from most starts, but not from a corner heading along the diagonal. Right: the diagonal always reaches the edge. Even in the closest call, starting in a corner and heading for the opposite one, it ends exactly on the far corner. Turn it any other way and more of it sticks out." %}

### A long rectangle

Now stretch the forest out: still 1 km wide, but 4 km long. The diagonal still works, but it is now 4.1 km long. That feels wasteful for a forest you could cross in 1 km, if only you knew which way to face. The trouble with walking straight is that you might be facing along the forest, and then any straight walk shorter than the diagonal can run down the middle without ever reaching a side.

So put a turn in the walk. Walk some distance, turn, and walk the same distance again: a V. In a forest this long the far ends hardly matter. What matters is the width. Whichever way you happen to be facing, the V reaches some distance across the forest. If that reach is less than 1 km for even one facing direction, the V can sit between the two long edges without touching either, and you stay lost. So the V is guaranteed to get you out exactly when it reaches at least 1 km across, **whichever way you face**.
<span class="sidenote">The V's in Figure 4 are at most 3.2 km from end to end, so they always fit along a 4 km forest. Only the width can stop them fitting.</span>

{% include lost-in-forest/fig-strip.html %}

The best V turns by 120°, so its two arms form two sides of an equilateral triangle. Its total length is $$4/\sqrt{3} \approx 2.31$$ km, much shorter than the 4.1 km diagonal. However you turn it, it reaches at least 1 km across, so it gets you out of a forest 1 km wide no matter how long the forest is.

So which should you walk, the diagonal or the V? It depends on how long the forest is. The diagonal of a forest 1 km wide and $$r$$ km long is $$\sqrt{1 + r^2}$$ km, which keeps growing as the forest gets longer, while the V stays at 2.31 km.

{% include lost-in-forest/fig-rect-compare.html %}

The two are equal when the forest is about 2.08 km long. In a shorter forest, walk the diagonal. In a longer one, walk the V.
<span class="sidenote">For a forest shorter than 2.08 km, no V at all beats the diagonal: the best "V" is one with its arms opened out into a straight line.</span>

Curved walks do even better than the V. The shortest walk that always gets you out of a long forest 1 km wide was found by Zalgaller in 1961. It is a mix of straight pieces and circular arcs, about **2.278 km** long (the dashed line in Figure 5). With it, the switch from the diagonal comes a little earlier, at about 2.05 km. And that is the full answer for a rectangle: the shorter of the diagonal and Zalgaller's curve.
<span class="sidenote">That nothing cleverer is hiding in between follows from a criterion of Jones and Schaer (1970): every path shorter than both of them fits somewhere inside the rectangle.</span>

## <span class="num">03</span>Which forests have been solved?

The circle and the rectangle are two of the few shapes where the answer is known. Seventy years after Bellman asked the question, the list of solved forests is still short.

{% include lost-in-forest/fig-overview.html %}

**Solved before.** For many "fat" shapes, such as the square and regular polygons with four or more sides, the answer is the same as for the circle: walk the longest straight line that fits. Triangles are where it gets hard. Even for the equilateral triangle, the best walk is not a straight line but a zigzag, found by Besicovitch in 1965, and proving that nothing beats it took until 2006. Beyond that, the answer is known for isosceles triangles with base angles between 45° and 60°, and, since this year, for one more isosceles triangle, the golden gnomon.

**Solved in this work.** The new results are about thin forests. Take a triangle whose two smaller angles add up to at most about 55°, with neither more than about 33°. Its shortest escape walk is Zalgaller's curve, scaled to the triangle's width: the same walk as for a long rectangle of that width. In other words, a thin enough triangle is exactly as hard to get out of as a long rectangle, even though it narrows to a point at each end. This includes triangles with three different angles, for which no answer at all was known before.
<span class="sidenote">The limits are exact: 55.1° and 33.2° are twice two angles, about 27.6° and 16.6°, that come from the shape of Zalgaller's curve. For isosceles triangles, Gibbs (2016) had already seen this numerically.</span>
Just past that limit, the best walk is Zalgaller's curve with one corner cut off, and its exact length is now known for a range of such triangles. The same thin-forest answer also holds for a family of long, symmetric trapezoids and for 19 other shapes.

These results are new and have not yet been peer reviewed. The proofs were developed with heavy AI assistance; key steps are checked by computer, in the Lean proof assistant and with interval arithmetic.
{: .todo}

**Still open.** Almost everything else. Even the 30°–60°–90° set-square triangle has only upper and lower bounds. Most triangles, most four-sided shapes, and shapes with dents are all open. For thin rhombi, for example, computer searches find bent walks that beat the diagonal, but nobody has proved which walk is best.

<!-- TODO: double-check these values against the references before publishing. -->

| Forest | Shortest escape walk | Length | Who |
|---|---|--:|---|
| Circle, diameter 1 | straight line | 1 | — |
| Square and other "fat" shapes | longest straight line | diameter | Gerriets & Poole (1974) |
| Rectangle, 1 × r, up to r ≈ 2.05 | diagonal | √(1 + r²) | Jones & Schaer (1970) |
| Rectangle, 1 × r, longer | Zalgaller's curve | ≈ 2.278 | Zalgaller (1961); Jones & Schaer (1970) |
| Equilateral triangle, side 1 | zigzag | √(27/28) ≈ 0.982 | Besicovitch (1965); Coulton & Movshovich (2006) |
| Isosceles triangle, base angles 45°–60° | Z-shaped zigzag | depends on the angle | Movshovich & Wetzel (2011); Movshovich (2012) |
| Golden gnomon (base angles 36°) | seven pieces, lines and arcs | exact constant | Temerev & Doria (2026) |
| Thin triangle, width 1 | Zalgaller's curve | ≈ 2.278 | this work |
| Slightly fatter thin triangle | Zalgaller's curve, one corner cut off | closed formula | this work |
| Long symmetric trapezoids, width 1 | Zalgaller's curve | ≈ 2.278 | this work |

Link to the paper and code here.
{: .todo}

## <span class="num">04</span>What about real forests?

Real forests aren't circles, rectangles or triangles. Their edges wander around fields, rivers and villages, and some come in several pieces. Figure 7 shows the outlines of eight forests, from a small wood in Romania to a national park in California.

Nobody knows the shortest escape walk for any of these shapes, and nobody is likely to work it out exactly. But two simple ideas from earlier pin the answer between a lower and an upper limit.

**The lower limit: the widest circle that fits inside.** Any walk stays within half its length of its own midpoint. So a walk shorter than the diameter of a circle can always be tucked inside that circle. If a circle 2 km across fits inside the forest, no walk shorter than 2 km can be guaranteed to get you out.

**The upper limit: the easier of two walks we already know.** A straight walk longer than the **greatest distance across** the forest, between its two points farthest apart, can't fit inside, so it always gets you out; that's the circle argument again. And every forest fits inside some strip, as wide as the forest is at its narrowest. Zalgaller's walk gets out of any strip, so it gets you out of the forest too, at 2.278 times that width. Whichever of these two is shorter gives the upper limit.

{% include lost-in-forest/fig-world.html caption="<b>Figure 7.</b> Eight real forests, each drawn at its own scale. The dashed circle is the widest circle that fits inside, which sets the lower limit on the escape walk. The blue line joins the two points farthest apart; in a forest with dents it can pass outside the trees. The upper limit is the shorter of that distance and 2.278 times the forest's narrowest width. Where an outline is in several pieces, only the largest is shown and used. Outlines are the boundaries mapped in OpenStreetMap (© OpenStreetMap contributors), mostly national parks and reserves, and include some fields and villages; clearings are filled in." %}

For a compact forest like Sherwood, the two limits are close: the answer is somewhere between 2.2 and 3.5 km. For long, thin forests the straight walk is wasteful. Redwood National Park is about 77 km from end to end, but it fits between two parallel lines 17 km apart, so Zalgaller's walk gets you out in at most 38 km, half the length of the straight walk.

Say what the reader should take from this, e.g. how far the limits are apart in practice, or which real forest is closest to a solved shape.
{: .todo}

## References

1. R. Bellman (1956). A minimization problem. *Bull. AMS* 62, 270.
2. V. A. Zalgaller (1961). How to get out of the woods? On a problem of Bellman. *Mat. Prosveshchenie* 6, 191–195.
3. A. S. Besicovitch (1965). On arcs that cannot be covered by an open equilateral triangle of side 1. *Math. Gaz.* 49, 286–288.
4. J. P. Jones & J. Schaer (1970). The worm problem. Univ. of Calgary Research Paper No. 100; see also J. Schaer & J. E. Wetzel (1972), Boxes for curves of constant length, *Israel J. Math.* 12, 257–265.
5. J. Gerriets & G. Poole (1974). Convex regions which cover arcs of constant length. *Amer. Math. Monthly* 81, 36–41.
6. S. R. Finch & J. E. Wetzel (2004). Lost in a forest. *Amer. Math. Monthly* 111, 645–654.
7. P. Coulton & Y. Movshovich (2006). Besicovitch triangles cover unit arcs. *Geom. Dedicata* 123, 79–88.
8. Y. Movshovich & J. E. Wetzel (2011). Escape paths of Besicovitch triangles. *J. Combin.* 2, 413–433.
9. Y. Movshovich (2012). Besicovitch triangles extended. *Geom. Dedicata* 159, 99–107.
10. P. Gibbs (2016). Lost in an isosceles triangle. viXra:1607.0015.
11. A. Temerev & A. Doria (2026). The exact solution of Bellman's lost-in-a-forest problem for the golden gnomon. arXiv:2607.24483.
{: .refs}
