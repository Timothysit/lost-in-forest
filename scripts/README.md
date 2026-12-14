# Code layout

Run everything from the repository root with the project's environment, e.g.
`.venv/bin/python scripts/proof/certify_fivepoint.py`. Outputs go to `results/`.

## `lif/`: shared modules
| Module | What it does |
|---|---|
| `zalgaller.py` | Zalgaller's curve, its angles φ, ψ and length ζ |
| `escape.py` | General escape-path optimiser for polygonal forests |
| `calibration.py` | The calibration of the proof: source measure, ledger walk |
| `fivepoint.py` | Five-point chains for the rigidity step (the 14 exceptional orders) |
| `freeness.py` | Polygon circuits, the free-direction test (Prop. N), Corollaries G and G′ |
| `truncated.py` | Truncated-caliper competitors and their certificate (`python -m lif.truncated`) |

## `scripts/proof/`: checks the proof and paper rely on
| Script | Checks |
|---|---|
| `certify_fivepoint.py`, `cert_kspace.py` | Five-point exclusion certificate (exact rationals); `cert_kspace.py` feeds the Lean data |
| `corner_slack_iv.py` | Uniform slack bound of Prop. C, in ball arithmetic |
| `lambda_check.py` | Randomised test of the Λ-configuration lemma |
| `sharpness_arc.py` | Numerical check of Prop. S |
| `corner_sharp.py` | End-to-end check of Prop. C |

## `scripts/polygons/`: general convex forests (paper §6–7)
`trapezoid_map.py` (the trapezoid map), `trap_skew_cut.py` (explicit E < ζ example), `atom_check.py` (local
analysis at the corner), `trapezoid_competitors.py` (truncated calipers for trapezoids), `disjunctive_ledger.py`
(partial lower bound). Conjecture T progress (proof notes §13): `low_chord_bound.py` (Lemma L check),
`disjunctive_map.py` (which undecided trapezoids the disjunctive ledger handles), `lemma_d_check.py` (Lemma D,
floating point) and `lemma_d_cert.py` (its interval-arithmetic certificate on 19 trapezoids; run with
`python scripts/polygons/lemma_d_cert.py 0.004 150`). Non-convex paths: `nonconvex_scan.py` (search), `nonconvex_calibration.py` (why the strip
measure is not enough) and `nonconvex_cert.py` (the exact witness-point certificate that completes Theorem T).

## `scripts/exploration/`: early numerics
Scans and experiments that led to the conjecture, plus two superseded checks (`corner_slack_cert.py`,
`trapezoid_check.py`). Not used by the proof.
