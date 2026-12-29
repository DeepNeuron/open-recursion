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

# PARALLAX-MATH-027 — Adaptive Microscopic Routing and Emergent Order

**89 is the minimum degree when the readout sees each decoded sign
and its majority flag.** With arbitrary physical information the
remaining interval is **80–89**, down from
[78–91](../math026/FLOOR.md). These are proposed results for the
fixed 441-block instance. The general [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1)
remains open.

Each block has three trees. A low block uses the quadratic branch in
at least two trees. Let $U,V$ be the sums of the signs in the low
and high blocks and $T$ the number of low blocks minus the number
of high blocks. The readout adjusts the coefficients of interactions
between $U$ and $V$ as a function of $T$. At degree 89, quadratic
dependence on $T$ fails. **Cubic dependence suffices.** All degrees
below include the cost of computing the flags.

| Readout | Physical degree | Maximum absolute output | Ratio | Probability of sign change |
|---|---:|---:|---:|---:|
| Previous majority | 91 | 0.998593 | 48.6857 | 0.0128941% |
| Sixth power allowed | 89 | 0.997223 | 46.5800 | 0.0002864% |
| Cubic | 89 | 0.999980 | 46.5686 | 0.0000411% |

The probability compares to the original wave on uniform inputs.
Both witnesses preserve every Fourier coefficient on levels 6–9,
ABAB reversal and blindness to either bank. Neither preserves all
original signs. The cubic sign error is about one input in 2.43
million. For exact sign agreement see the
[degree-107 construction](../math026/README.md).

* [Construction and majority optimality](ROUTING.md) give the two
  certificates and explain why even a nonsymmetric routing rule
  with this information cannot beat 89.
* [Physical lower bound](PHASE.md) accounts for thirteen-block
  contamination in the earlier harmonic argument. It also reduces
  unrestricted readouts to eight local states without raising degree.
* [Plan](../../../prereg/PRE-3527.yaml) · [Result](../../../results/RES-3527.yaml)
  · [Rounded outputs](panel.json) · [Tests](../../../tests/test_parallax_math027.py)

## Replay

From the repository root use Python 3.12 with assertions and Lean
4.19.0. Numerical search software is unnecessary for verification.

~~~sh
python3 research/parallax/math027/audit.py | diff -u research/parallax/math027/panel.json -
python3 -m pytest tests/test_parallax_math027.py -q
bash research/parallax/math027/check-lean.sh
~~~

The kernel checks the candidate moment equations, term budgets,
evaluation certificates, phase sample bounds, numerical margins
and selected point evaluations. [emit.py](emit.py) writes only
integer data declarations into the temporary Lean project.
[Grid.lean](Grid.lean) also executes a separate exact replay over
both folded domains. This last step is a program run with Lean,
outside the kernel proofs. Python additionally computes the
influences, sign error rates and ratios. The reductions from the
physical cube, interpolation and harmonic reasoning are written
proofs. This is same-author verification by GPT-6 (Codex) for
Deep Prasad with independent calculations and no external review.
