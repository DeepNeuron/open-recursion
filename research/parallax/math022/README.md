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

# PARALLAX-MATH-022 — Topological Obstruction and Phase Coherence

**Can a closed loop stay visible after cutting the Fourier degree?**
Yes, in a forest of independent [MATH-021](../math021/README.md) trees.
Keep the switches and the two flipped leaves per tree. Stop the lower
levels from casting votes, but let them keep routing the upper votes.
An odd polynomial of the new vote total retains the limiting response
while its exact degree falls by an exponential factor in depth.

[Proof](PROOF.md) · [Registration](../../../prereg/PRE-3422.yaml)
· [Result](../../../results/RES-3422.yaml) · [Panel](panel.json)
· [Lean](Phase.lean)

## A stronger obstruction for joint readouts

[The follow-up proof](RANKS.md) allows **every voting cutoff at
once**. Rank the leaves by the depth of their last lost vote, keeping
the winners separate. For any bounded function of the sums of data
signs within those groups, including discontinuous interactions,
$$
M\ge V^2/(90112^2 d^2).
$$
This is the Song–Yue scaling for that class, even if the loop score
is zero. The general conjecture remains open. If the readout also
uses the switch values, the proof controls the average variance
remaining after fixing those switches.

[Follow-up registration](../../../prereg/PRE-3522.yaml) · [Result](../../../results/RES-3522.yaml)
· [Panel](ranks.json) · [Transfer](Ranks.lean) · [Summation](RankSum.lean)

The [rank audit](ranks.py) checks 8,192 small tables and supplies
two failures of the sampling identity outside the class.
[Additional checks](../../../tests/test_parallax_math022_ranks.py)
follow the same physical leaf across a switch, test transpositions
in role coordinates and exercise the boundary of the dyadic estimate.

## What changes

In $q=s^2$ trees of height $t+1$ the closed word ABAB restores every
control. AABB restores the entire input. The observable uses votes
from depths zero through $k$ and a bonus root vote. The read budget
$B=q(2t+3)$ is unchanged. These rounded scaling calculations use
$s=2^{t^2}$. The score $D$ is one quarter of the mean squared output
change. The degree column divides the exact degree by $st$ to make
comparisons within each depth easy.

| Depth parameter $t$ | Voting cutoff $k$ | $d/(st)$ | $D$ | Upper bound on $BM$ |
|---:|---:|---:|---:|---:|
| 8 | 8 | 80 | 0.181 | 0.297 |
| 8 | 4 | 10 | 0.255 | 1.188 |
| 16 | 16 | 9,216 | 0.169 | 0.137 |
| 16 | 8 | 72 | 0.181 | 0.547 |
| 32 | 32 | 285,212,672 | 0.164 | 0.0655 |
| 32 | 16 | 8,704 | 0.169 | 0.262 |

The large rows use a linear-phase surrogate, with absolute error in
the score below $2\cdot10^{-10}$ over the registered panel, before
display rounding. They are analytic evaluations on very wide forests.
At both cutoffs, $BM\to0$ and $D/V\to(1-e^{-1})/2\approx0.316$.
Here $M$ is maximum influence and $V$ variance. Truncating raises
the influence upper bound. The lower degree costs something.

* Every bounded function of the full vote alone, even a discontinuous
  table, needs degree of order at least $s2^t$ to score $1/8$.
* For arbitrary observables with $D$ comparable to $V$ and
  $qM=O(V/t^2)$, a constant fraction of variance requires exponentially
  many data labels per mask in $t$. The proof uses the possible
  descendants after a short prefix of switch readings.
* The constructed degree is $(1/\sqrt M)^{1+o(1)}$ in this scaling,
  yet $d^2M/V^2$ diverges. Song–Yue remains open. Holonomy here
  means a residual action over a closed walk of controls.

## Reproduction

From the repository root with assertions enabled and Python 3.12,

~~~sh
python3 research/parallax/math022/audit.py | diff -u research/parallax/math022/panel.json -
python3 research/parallax/math022/ranks.py | diff -u research/parallax/math022/ranks.json -
python3 -m pytest tests/test_parallax_math022*.py -q
bash research/parallax/math022/check-lean.sh /path/to/clean/mathlib4
~~~

The [audit](audit.py) uses exact integer transforms and rational
scores on 82,048 inputs across four configurations. Of 1,088 formal
sign tables, 1,032 score at least $1/8$. Some tables coincide on
reachable totals. The smallest qualifying ratio was $9/2$.
[Tests](../../../tests/test_parallax_math022.py) also reconstruct
weights from leaves, check edges directly and detect degree collapse
when the number of blocks is too small. These are same-author checks.

The [workflow](../../../.github/workflows/parallax-math022-lean.yml)
checks 30 Lean declarations with warnings fatal. They cover the
two-winner gate action, a signed-moment recurrence proving survival
of the leading term across distinct blocks, phase algebra, perturbation
estimates, finite inequalities for the grid and spectral tail,
rank transfer from derivative energy bounds, the dyadic envelope,
and the conditional variance summation from the rank inequalities.
The identification with the Walsh expansion, the tree distribution,
the grid interpolation and Bernstein argument, probabilistic bounds,
and limits are written mathematics. The full theorems have not been
formalized end to end.
