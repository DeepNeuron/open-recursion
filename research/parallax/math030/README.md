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

# PARALLAX-MATH-030 — Environmental Mediation and Nonlocal Compensation

**Degree 80 is excluded for the fixed 441-block wave.** The proposed
physical interval is now **81–89**. The upper endpoint uses the
[MATH-027 construction](../math027/README.md). The argument allows
all physical coordinates, asymmetric readouts and every permitted
interaction with the other 430 blocks. It only needs the prescribed
correlation and the pointwise output bound. It leaves the general
[Song–Yue conjecture](https://hexagonmath.org/2612.03302v1) open.

[The preceding result](../math029/PROOF.md) forced some interactions
to depend on flags outside their eleven sites. The same coefficients
must work at every population. We can therefore combine observations
at different populations to cancel their dependence on the outside
flags. One particularly useful observation merges types 0 and 1 into
one sign sum and types 2 and 3 into another. It keeps the distinction
between the two sums while averaging over which sites carry each sign.

| Order-eleven signal | Magnitude |
|---|---:|
| Required by the wave and the box | > 0.524 |
| Cost of 269 normalized measurements at 246 populations | 0.508943317705 |
| Combined residual allowance | < 0.000000000000000001 |
| Additional contribution of cubic counts 0–2 | < 0.0003 |
| Total possible at physical degree at most 80 | < 0.510 |

In fact every degree-80 readout in the box has absolute correlation
with the decoded sign sum below 9.253. Its level 6–9 projection has
uniform RMS distance greater than 0.000770 from the target.

[Proof](PROOF.md) · [Plan](../../../prereg/PRE-3530.yaml) ·
[Result](../../../results/RES-3530.yaml) · [Tests](../../../tests/test_parallax_math030.py)

## Replay

Run from the repository root with Python 3.12 and Lean 4.19.0.

~~~sh
python3 research/parallax/math030/audit.py
python3 -m pytest tests/test_parallax_math030.py -q
bash research/parallax/math030/check-lean.sh
~~~

The files in [rules](rules/) are a single certificate split for
review. No solver is needed. Python uses exact rational arithmetic
and signed binomial sums. Lean reads the same integers independently
and uses a monic polynomial recurrence, different formulas for the
outside flags and controlled integer rounding.

The Lean kernel checks the degree alternatives, a weighted-sum lemma,
rounding budget, final scalar implications and earlier phase bounds.
[Replay.lean](Replay.lean) executes the full integer calculation
outside the kernel. The cube reduction, orbit expansion and
interpolation argument are written proofs. Same-author investigation
with separate calculation routes, pending external review.
