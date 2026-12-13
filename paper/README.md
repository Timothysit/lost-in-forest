# Paper draft

- `main.tex`: the paper (amsart). Build with any LaTeX engine from this folder, e.g. `latexmk -pdf main.tex` or
  `tectonic main.tex`.
- `figures.py`: regenerates `fig/*.pdf` from the repo root: `.venv/bin/python paper/figures.py`. It uses sciplotlib's
  `modern` stylesheet (the installed package if present, otherwise `$SCIPLOTLIB_DIR` or `~/sciplotlib`).
- Source of truth for every proof detail: `../proof_thin_triangles.md`.

Before posting: fill in the author, the acknowledgements (reviewers, AI-assistance statement) and the bracketed
reference details, then re-check arXiv for concurrent work (see `../NOVELTY.md`).
