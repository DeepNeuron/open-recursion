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

# PARALLAX-MATH-028 — Microscopic Multiplicity and Phase-Resolved Transport

**A common phase can hide a violation of the output bound.** At degree
80 we can reproduce the entire conditional readout of the degree-89
solution and pass the two high-harmonic tests, even with separate branch
phases and a different population mix in every block. On one physical
input the proposed output is **+9.269229326** and the original wave
is **−1**. The allowed interval is [−1,1].

The useful test varies the four population sign sums independently.
At degree 80 the 39 most expensive eleven-block profiles together
supply less than 0.481 of a required signal above 0.524. Every solution
therefore needs **more than 0.043 from profiles with at most 12 cubic
branches**. Yet it must also carry **more than 0.021 of absolute
coefficient mass at the full degree-80 boundary** in the phase
polynomial. These constraints can overlap when unused flags contribute.
They are simultaneous necessary conditions.

| Question for the fixed 441-block wave | Result |
|---|---|
| Minimum with the conditional box and two high-harmonic bounds | 80 |
| Minimum with the physical box and arbitrary information | Still 80–89 |
| Minimum with only the majority flag and decoded sign | 89 from [MATH-027](../math027/README.md) |
| General [Song–Yue conjecture](https://hexagonmath.org/2612.03302v1) | No conclusion |

[Proof and counterexample to sufficiency](PROOF.md) · [Plan](../../../prereg/PRE-3528.yaml)
· [Result](../../../results/RES-3528.yaml) · [Tests](../../../tests/test_parallax_math028.py)

## Reproduce

Run from the repository root with Python 3.12 and Lean 4.19.0.

~~~sh
python3 research/parallax/math028/audit.py
python3 -m pytest tests/test_parallax_math028.py -q
bash research/parallax/math028/check-lean.sh
~~~

Python recomputes the projection by character moments and checks all
442 logical layers. Lean checks the degree alternatives, all 39
interpolation grids and their cost bounds, the signal threshold, phase
leakage, four boundary residuals, the cubic control's leading term
and the extremal population arithmetic. The kernel reads integer
declarations from the two emitters. The harmonic extraction, tensor
interpolation argument, physical lift and optimality of the population
allocation are written proofs. This is a same-author investigation with
independent calculations, pending external review.

## Other attempts

Exploratory LPs used the majority aggregates $U,V,T$, the signed sums
$P,Q$ on types 0 and 2, the sum $R$ of individual flags and the sum
$D$ of within-block pair products. Their respective weight bounds
are 7, 9, 12, 6, 8, 4 and 8. At cap 88 the odd monomial search affine
in the last four variables had 501 terms. A preliminary scaling error
in the contrast calculation was corrected before the later trials.
The joint search stopped without a decision. Two narrower runs, one
affine in $P,Q$ and one affine in $R$, suggested upper bounds near
9.255 and 9.240. The local execution environment went offline before
the evaluation rules could be independently replayed and preserved.
Neither estimate is used as a bound. No witness or exclusion is claimed
from these searches.
