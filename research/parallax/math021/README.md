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

# PARALLAX-MATH-021 — Criticality and Perturbation Transport

**How much can adaptive routing improve a collective perturbation?**
Let $D$ be one quarter of the mean squared output change, $B$ the expected
number of distinct sites read and $M$ the largest individual influence.
Under the uniformity assumptions in [the proof](PROOF.md), the worst-case
amplification $D/(BM)$ has order $d$ in the polynomial degree. In a
compatible schedule with $b$ parallel read rounds it is at most $b$.
The lower example uses reversible operations.

**Exploratory counterexample in [§7](PROOF.md#7-post-panel-counterexample--a-half-turn-on-the-same-tree).**
Using a sine of the unnormalized tree votes, one routed flip reverses
the output on every input. Variance tends to 1/2 and $BM$ tends to
zero. Even perfect response cannot give a degree-free comparison.
Here $B^2M$ stays bounded above and below, and a constant fraction
of variance lies on masks with exponentially many data labels in
the tree height. This defeats a proposed proof step for Song–Yue.

[Registration](../../../prereg/PRE-3121.yaml) · [Result](../../../results/RES-3122.yaml)
· [Exact panel](panel.json) · [Proof](PROOF.md)

## Collective loops and fixed flips

[The follow-up proof](COLLECTIVE.md) compares any compatible schedule
with one fixed flip. Write $B_j$ for expected new reads in round $j$.
Some fixed flip scores at least $D/4$ using at most
$\lceil(\sum_j\sqrt{B_j})^2\rceil$ sites, at most $\lceil bB\rceil$.
The schedule question in §8 of the original proof is equivalent to
Song–Yue. The existence of such witnesses remains open.

On the sine tree a single root loop becomes invisible in the limit.
At intermediate scales, parallel loops can move a constant share of
variance. At height 16 these are **bound calculations** for a score
of at least $3/32$, with one pair of leaf flips per block.

| Subtree height | Blocks | Rounds | Reads |
|---:|---:|---:|---:|
| 3 | 73 | 3 | 511 |
| 5 | 19 | 5 | 209 |
| 9 | 5 | 9 | 95 |

[Registration](../../../prereg/PRE-3421.yaml) · [Result](../../../results/RES-3421.yaml)
· [Panel](collective.json) · [Lean](Collective.lean)

The [new checks](../../../tests/test_parallax_math021_collective.py)
include a separate five-bit attack using 6,560 nonzero coefficient
vectors, a comparison at equal reads and a failure when freshness is
dropped. The numerical experiment uses all inputs for heights two and
three. The crossover limit is a written derivation.

## A reversible example

A reads and flips the root control. B follows the switches and flips
the selected data sign. The grouped word AABB has zero terminal score.
ABAB restores the controls while changing two data signs. Compare these
words at equal gate count. The single B column has the same read budget
as the best fixed flip in the previous column.

| Height | Inputs checked | Best fixed | Single B | ABAB | B score / variance |
|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 1 | 1 | 1 | 1 |
| 2 | 128 | 15/32 | 9/16 | 5/8 | 9/10 |
| 3 | 32,768 | 11/64 | 1/4 | 5/16 | 8/11 |

The advantage over fixed flips grows, but the variance fraction
eventually goes to zero. Section 6 rules out a macroscopic shortcut for this routing policy
when the response is linear in leaf data and the maximum influence
is negligible compared with variance. Section 7 escapes that restriction with a nonlinear readout. In a second, smooth example, a local path must cross a barrier.
A fully informed intervention changes order $\sqrt n$ signs on average
to reverse magnetization. A read procedure satisfying §1 needs order
$n$ reads for a constant response. Neither result refutes Song–Yue.

## Checks

From the repository root with Python 3.12 and assertions enabled,

~~~sh
python3 research/parallax/math021/audit.py | diff -u research/parallax/math021/panel.json -
python3 research/parallax/math021/collective.py | diff -u research/parallax/math021/collective.json -
python3 -m pytest tests/test_parallax_math021*.py -q
bash research/parallax/math021/check-lean.sh /path/to/clean/mathlib4
~~~

The [audit](audit.py) exhausts full inputs through height three and
uses a single path transform through height twelve. Larger heights
are formula evaluations. [Tests](../../../tests/test_parallax_math021.py)
include an independent subtree representation, a search over ternary
homogeneous coefficients, a biased endpoint that breaks a hypothesis,
and post-panel checks of longer comparisons, the smooth barrier and
the uniformity of minimal reflection, and the prefix bound for every
two-character sum and difference on the height-two tree. Exploratory
phase tests check integer shifts and floating-point scores on the
full cubes at heights two and three, and vote counts and the product
bound through height 16. These are same-author checks.

[Lean](PathBudget.lean) covers finite norm and aggregation inequalities,
replay and budget estimates, scalar tree relations, a crossing step,
the moment-to-read bound and the phase and sign-reversal algebra. The [workflow](../../../.github/workflows/parallax-math021-lean.yml)
pins Lean and Mathlib v4.19.0 and checks 35 declarations with warnings
fatal. The probabilistic hypotheses, Walsh calculations, tree
construction, trigonometric, path and limiting arguments and the
end-to-end claims are written mathematics.

The 12 added Lean lemmas include the finite filter and rounding
argument, conditional on the response and expected-subflip estimates,
product attenuation and cost inequalities. The coupling argument,
probability calculations, block geometry, trigonometric estimates and
limit remain written proofs.
