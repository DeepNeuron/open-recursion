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

# PARALLAX-MATH-004 · Compatible Concentration and Overlapping Interactions

**When do overlapping local measurements imply large individual influence?**
For a bounded sign-cube polynomial, assign each block a fractional weight
so that every bit has total load at most one. Apply optional signed
permutation averaging inside each block. A common bound $K$ on the
weighted sum of local peaks gives

$$
\max_i I_i(f)\ \ge\
\left(\frac{1}{K}\sum_B\lambda_B\,v_B/\sqrt{C_B}\right)^2.
$$

Here $v_B$ is the local variance. Each penalty $C_B$ can come from a fourth
moment or from capturing a share of second moments on a rare event.
[Proof §§4–5](PROOF.md) construct two peak bounds and explain the remaining
gap to the unrestricted Song–Yue conjecture. A family of mutually
intersecting blocks can recover all variance even as the best disjoint
selection from that family captures a vanishing fraction.

**Where the method fails.** The [analytic stress test](OBSTRUCTION.md)
adds an arbitrarily weak interaction on every set of size $d$. Both
whole-input estimates can lose two powers of degree against the target
even after optimizing the blocks. Estimating the two levels separately
recovers the correct order for that family.

**What survives mixing?** The cross term between reconstruction and
residual is nonnegative on each whole level. For a given bit this holds
for every input exactly when the mixture cannot transfer an omitted
mode into one containing that bit. See [proof §§1–3](PROOF.md).
[The physical comparison](PHYSICS.md) gives an open membrane model,
a moving-window balance and distinct tests for electronic reconstruction,
bound excitons and exciton–polaritons.

## Adversarial checks

The [registered plan](../../../prereg/PRE-3104.yaml) precedes the code.
The [result](../../../results/RES-3105.yaml) records the complete run.
Every three-bit sign table was evaluated on the triangle of pairs at
half weight, once raw and with all eight choices of swap signs.
[Exact witnesses and traces](panel.json) include constants in the panel.
All comparisons and bounds passed. The two projection methods use
different representations, with a common author. External reproduction
and independent review remain open.

| Deliberately weakened claim | Counterexamples |
| --- | ---: |
| Reconstructed and residual variances always add | 2,238 / 2,304 |
| The first-bit cross term is always nonnegative | 192 / 2,304 |
| Unit weights on all three raw pairs still respect variance | 174 / 256 |
| Preserving the flow histogram suffices for stepwise energy balance | 4 / 4 synthetic steps after reversal |

## Verification map

| Source | What Lean checks |
| --- | --- |
| [Overlap.lean](Overlap.lean) | Fractional summation given prices and capacity, weighted certificate given local inequalities, exact disagreement, cross-term identity and sign given local projection orthogonality, norm expansion, scalar midpoint work and three-channel passivity |
| [Compatibility.lean](Compatibility.lean) | The two directions of the retained/omitted matrix criterion given the sign for inputs supported on the retained part |
| [MATH-003](../math003/Conservation.lean) | Reused finite sum inequality and earlier local ingredients |

The Walsh interpretation, group action, common row construction using
Turturean's theorem, clock argument, comparison of block families, obstruction and
physical interpretation are written arguments. The finite panel and
midpoint solver run in Python. No full formalization of the analytic
argument, empirical detection, new priority claim or general conjecture
resolution is asserted.

## Reproduce from repository root

Use Python 3.12 and the repository test dependencies. The standalone
panel uses the standard library. The Lean check requires Lean 4.19.0
and a clean Mathlib v4.19.0 checkout with dependencies and compiled
imports. The script checks the revision, builds in a temporary directory,
treats warnings as errors and checks the printed axioms. It runs separately
from the Python tests.

~~~sh
python3 research/parallax/math004/audit.py | diff -u research/parallax/math004/panel.json -
python -m pytest tests/test_parallax_math004.py -q
bash research/parallax/math004/check-lean.sh /path/to/mathlib4
~~~
