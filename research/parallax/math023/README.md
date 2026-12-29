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

# PARALLAX-MATH-023 — Symmetry Breaking and Perturbation Localization

**Can a moving set of leaves carry most of the signal?** Yes, but
tracking those leaves requires sensitivity to the routing switches.
This tradeoff survives arbitrary violations of the within-rank
symmetry used in [MATH-022](../math022/RANKS.md).

[Proof](PROOF.md) · [Registration](../../../prereg/PRE-3523.yaml)
· [Result](../../../results/RES-3523.yaml) · [Exact panel](panel.json)

## The sharp bound

Hold the data fixed and toggle entire levels of switches. Choose
$L$ settings giving disjoint sets of winners. Write $E$ for variance
remaining after the switches are known, $G$ for the portion predictable
from the current winners and $W$ for the variance of the centered
output under those reroutings. Then
$$
\sqrt{LG}\le\sqrt{E-W}+\sqrt{(L-1)W}.
$$
If rerouting costs nothing, the winners can explain at most $1/L$
of the data variance. If they explain everything, rerouting must
cost at least $1-1/L$ of it. Giving the winner weight one and all
other leaves the same weight between zero and one attains equality
throughout this tradeoff.

The original ABAB score measures change. Here we measure prediction.
A product of a winner sign and an unseen independent sign can reverse
perfectly while its conditional mean given that winner stays zero.

## What fails under asymmetry

The [audit](audit.py) exhausts every sign table on four ordered roles.
The table below counts violations of $G\le E/L$ after ignoring $W$.

| Cut depth | Routes | Violations | Of these, asymmetric | Violations with charge |
|---:|---:|---:|---:|---:|
| 0 | 2 | 274 | 192 | 0 |
| 0 | 4 | 3,466 | 2,960 | 0 |
| 1 | 2 | 2,494 | 1,888 | 0 |

The rows reuse the same 65,536 tables. The two constant tables do
not contribute any failures. Symmetry here exchanges the two bottom
losers. [Additional checks](../../../tests/test_parallax_math023.py)
compare role and physical coordinates, include arbitrary switch effects
and test intermediate equality cases. These are same-author checks.

## Consequence for Song–Yue

At a cut specified in [§4](PROOF.md), allow the predictor to see
the switches, the current winners when granted, and signed sums of
groups of remaining data. The groups and signs may depend on what
was already seen. If $K$ bounds the fragmentation defined in §3
and $e$ is mean squared prediction error, the four-route argument
gives
$$
E\le2e+5120 K d\sqrt M .
$$
Thus a predictor with $E-2e\ge\eta V$ gives
$d^2 M/V^2\ge(\eta/(5120K))^2$. This covers approximate prediction
with broken symmetry. Existence of such a predictor for every bounded
low-degree function remains open.

## Checks

With Python 3.12 and assertions enabled, from the repository root,

~~~sh
python3 research/parallax/math023/audit.py | diff -u research/parallax/math023/panel.json -
python3 -m pytest tests/test_parallax_math023.py -q
bash research/parallax/math023/check-lean.sh /path/to/clean/mathlib4
~~~

[Orbit.lean](Orbit.lean) proves the finite coefficient inequality
from the one-column support property and zero-mean decomposition.
[Capture.lean](Capture.lean) handles a finite switch budget, projection
identity, cell aggregation, balancing and ratio implications. The
[workflow](../../../.github/workflows/parallax-math023-lean.yml) pins
Lean and Mathlib 4.19.0 and checks 16 declarations. Identification of
the coefficients, the rerouting construction, the conditional grid
estimate, choice of cut and limiting statements are written mathematics.
