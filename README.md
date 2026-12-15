# The shortest escape path from a thin triangular forest

![A thin-triangle forest with Zalgaller's escape path](assets/forest.png)

*Work in progress.*

## About this project

Recently, there has been a lot of news about researchers using AI to solve big mathematical problems such as the Riemann hypothesis and more recently the abc conjecture. This got me curious about to what extent such efforts actually require a good human prompter with high level understanding of mathematics in order to produce useful results. So, as an experiment over the weekend, I decided to pick what seemed to me to be a recreational unsolved mathematical problem based on watching Numberphile videos, and see what comes out of it. Originally I wanted to work on the moving sofa problem but I was told by Claude that this is basically solved, so I took its suggestion and "worked" on the lost-in-a-forest problem instead. And it seemed to have made some progress for forests in the shape of thin triangles that I think will at least be harmless, and hopefully at most somewhat useful to someone out there, to share.

I (as a neuroscientist with some very mild mathematical background) provided little intellectual input. But I do find these mathematical puzzles fun to think about and I also like to make visualizations. So although my weekend has ended and I should get back to my normal work soon, I do want to work on a blog post / some form of long-form to explain the original mathematical puzzle, and (hopefully) gain some understanding of the putative advances presented here and communicate it with cool visualizations. But for now I only leave you with the technical pdf and lean code Claude has generated and a table to remind me what to do next.

Tim (2026-12-13)

## Which forests have been solved?

You are lost in a forest whose shape you know, but you don't know where you are or which way you are facing. What is the shortest walk that is guaranteed to get you out? (Bellman, 1956.) The answer is known for only a handful of shapes:

![Which forest shapes have a known shortest escape walk: solved before, solved in this work, and still open](assets/solved_shapes.svg)

Blue lines are the escape walks, each drawn where it fits most tightly in its forest. Shapes are not to a common scale. The walks for the 50° isosceles triangle and the golden gnomon were computed numerically. The precise conditions for "thin" and "long" are in the [paper](paper/main.pdf).

## Status

The write-up is [paper/main.pdf](paper/main.pdf); the full working notes are in
[proof_thin_triangles.md](proof_thin_triangles.md).

| | Work | Where |
|---|---|---|
| ✅ | **Main theorem**: a thin triangular forest is exactly as hard to escape as an endless corridor of the same width | [Paper](paper/main.pdf) |
| ✅ | **Slightly fatter triangles**: once the triangle is a bit too fat for the corridor answer, the shortest escape path is a new curve that cuts the corridor path's corner; its exact length is found for a whole range of such triangles, and the edge of that range is proved to be exactly where the formula stops working (reviewed; key steps also checked in Lean) | [Paper](paper/main.pdf) §8 |
| ✅ | **Thin trapezoids**: the corridor answer also holds for whole families of trapezoid-shaped forests, symmetric and lopsided, and for 19 further shapes, most of which contain no suitable triangle (reviewed) | [Paper](paper/main.pdf) §9 |
| ✅ | **Computer-checked steps** (Lean 4, interval arithmetic) | [lean/](lean/), [Paper](paper/main.pdf) App. A |
| ✅ | **Novelty check** | [NOVELTY.md](NOVELTY.md) |
| 🚧 | **Blog post**: layman intro to the problem and my experience | Planned |
| 🚧 | **Next technical step**: find the shortest path just beyond the corner-cutting range (we can show the old curve stops being optimal there, but not yet what replaces it), and widen the trapezoid families | [Paper](paper/main.pdf) §10 |
