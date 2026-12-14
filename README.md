# The shortest escape path from a thin triangular forest

![A thin-triangle forest with Zalgaller's escape path](assets/forest.png)

*Work in progress.*

## About this project

Recently, there has been a lot of news about researchers using AI to solve big mathematical problems such as the Riemann hypothesis and more recently the abc conjecture. This got me curious about to what extent such efforts actually require a good human prompter with high level understanding of mathematics in order to produce useful results. So, as an experiment over the weekend, I decided to pick what seemed to me to be a recreational unsolved mathematical problem based on watching Numberphile videos, and see what comes out of it. Originally I wanted to work on the moving sofa problem but I was told by Claude that this is basically solved, so I took its suggestion and "worked" on the lost-in-a-forest problem instead. And it seemed to have made some progress for forests in the shape of thin triangles that I think will at least be harmless, and hopefully at most somewhat useful to someone out there, to share.

I (as a neuroscientist with some very mild mathematical background) provided little intellectual input. But I do find these mathematical puzzles fun to think about and I also like to make visualizations. So although my weekend has ended and I should get back to my normal work soon, I do want to work on a blog post / some form of long-form to explain the original mathematical puzzle, and (hopefully) gain some understanding of the putative advances presented here and communicate it with cool visualizations. But for now I only leave you with the technical pdf and lean code Claude has generated and a table to remind me what to do next.

Tim (2026-12-13)

## Status

The write-up is [paper/main.pdf](paper/main.pdf); the full working notes are in
[proof_thin_triangles.md](proof_thin_triangles.md).

| | Work | Where |
|---|---|---|
| ✅ | **Main theorem**: a thin triangular forest is exactly as hard to escape as an endless corridor of the same width | [Paper](paper/main.pdf) |
| ✅ | **Thin trapezoids**: the same is true for 19 trapezoid-shaped forests that contain no such triangle (reviewed; the non-convex step is also checked in Lean) | [Paper](paper/main.pdf) §8 |
| ✅ | **Computer-checked steps** (Lean 4, interval arithmetic) | [lean/](lean/), [Paper](paper/main.pdf) App. A |
| ✅ | **Novelty check** | [NOVELTY.md](NOVELTY.md) |
| 🚧 | **Blog post**: layman intro to the problem and my experience | Planned |
| 🚧 | **Next technical step**: extend the trapezoid result from 19 specific shapes to whole families | [Paper](paper/main.pdf) §8–9 |
