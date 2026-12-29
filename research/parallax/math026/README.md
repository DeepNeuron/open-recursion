---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
---

# PARALLAX-MATH-026 — Microscopic Bypass and Cross-Scale Compensation

**The degree gap narrows from 70–99 to 78–91.** The degree-99
minimum in [MATH-025](../math025/README.md) applies to readouts
of the 441 decoded signs alone. A single extra bit per block lets
the correction depend on how those signs were realized. The extra
bit has a physical Fourier cost, included below.

**[MATH-026B](FLOOR.md)** adds the lower bound after the initial
70–91 result. A five-node interpolation test forces a large
order-eleven coefficient. Biasing the microscopic branches bounds
the same coefficient from above. The two bounds clash through
degree 77 for arbitrary physical readouts, through 84 for majority
flags and through 91 for the first-tree split.

All rows preserve the entire projection on levels 6–9 of the
[MATH-024](../math024/PROOF.md) wave, pointwise ABAB reversal and
the conditional output law given either bank. The last column
requires the original output sign at **every** physical input.

| Readout | Degree | Tail share | Song–Yue ratio | All signs |
|---|---:|---:|---:|:---:|
| Decoded only, MATH-025 | 99 | 1.02332% | 57.6114 | No |
| First tree flag | 95 | 1.05391% | 53.0664 | No |
| Majority flag | **91** | 1.05410% | **48.6857** | No |
| Decoded, sign constrained, MATH-025 | 117 | 1.02564% | 80.4676 | Yes |
| Majority, sign constrained | **107** | 1.03745% | **67.3075** | Yes |

The degree-91 readout pays slightly *more* tail variance. It saves
degree by concentrating the highest interactions on blocks where
at least two trees use only two leaves each. At decoded sum 235,
changing the branches alone can move the output from +0.9361 to
−0.0106. Use the degree-107 witness if that is unacceptable.

[Proof, controls and limits](PROOF.md) · [Exact checker](audit.py)
· [Rounded output](panel.json) · [Plan](../../../prereg/PRE-3526.yaml)
· [Result](../../../results/RES-3526.yaml)

## Verification

From the repository root with Python 3.12 and assertions enabled,

~~~sh
python3 research/parallax/math026/audit.py | diff -u research/parallax/math026/panel.json -
python3 research/parallax/math026/floor.py
python3 -m pytest tests/test_parallax_math026*.py -q
bash research/parallax/math026/check-lean.sh /path/to/clean/mathlib4
~~~

* [Channels.lean](Channels.lean) checks both local flips, branch
  selection, majority grades and mask marginals.
* [Moments.lean](Moments.lean) checks the three repaired coefficient
  lists, both moment equations via even set partitions, weighted
  degree budgets and top terms, and the sign disagreement. The
  Python tests bind the lists to the exact repaired seeds. They also
  recompute the peak by flipping all 18 active sites of a block and
  integrating the other 440 blocks under conditional binomial laws.
* [Compensation.lean](Compensation.lean) proves the real quadratic
  bound, signed interval implication, projection adjustment and
  local energy identity. The script checks reported axioms with
  Lean 4.19.0 and pinned Mathlib.
* [FloorNumbers.lean](FloorNumbers.lean) checks the integer
  quadrature and cap certificates. [FloorBridge.lean](FloorBridge.lean)
  checks the reconstruction, cancellation and inequality steps.
  [FLOOR.md](FLOOR.md) identifies the analytic steps proved on paper.
* Python checks all 97,682 intervals per witness, variance, peak
  influence and ratios in exact arithmetic. The physical projection
  argument, link from the moment formulas to expectations, degree
  lower bounds and spectral interpretation are paper proofs.
  The complete computation has partial Lean coverage.

Same-author investigation by GPT-6 (Codex) for Deep Prasad. The
majority and strict sign versions are exploratory. This gives finite
witnesses, with no claim of optimality, independent review or
resolution of the [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1).
