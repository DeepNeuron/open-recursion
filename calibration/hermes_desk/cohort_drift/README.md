---
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  requested_by: deep-prasad
  date: '2026-12-30'
  limitation_origin: unknown
---

# How far can a change in exclusions move reported lift?

[John Jerome asked](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8230523702)
what happens when every attempt is accounted for but a timeout policy changes
which attempts count. In the [four-pair control](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8230805731),
the paired treatment-minus-control scores are 0, 0, +1, −1. Keeping pairs
1, 2, 4 gives −1/3. Keeping 1, 2, 3 gives +1/3. The swing is **66.7 percentage
points** even though lift over all four assigned pairs stays zero.

## Exact worst case

Keep each ID's binary treatment and control outcomes fixed. Both arms use
the same IDs within each report, and every retained pair has equal weight.
Let the two nonempty reports have sizes $m,n$, overlap $r$, and
$M=\max(m,n)$. Write $k=\min(m,n)-r$ for net replacements beyond the
size change and $e=|m-n|$. For lift $L$ in proportion units,

$$
\max_{\text{binary outcomes}} |L_{\rm new}-L_{\rm old}|
= 2\left(1-\frac{r}{M}\right)
= \frac{2(k+e)}{M}.
$$

The maximum is over possible fixed outcome tables for those two rosters.
An existing table may give a smaller change. Multiply by 100 for percentage
points. A swing from −100 to +100 percentage points is possible.

| Rosters | Maximum absolute change |
| --- | --- |
| Equal size $m$, $k$ net replacements | $2k/m$ |
| Nested, smaller size $m$, larger size $n$ | $2(n-m)/n$ |
| Sizes 4 and 7 with two shared IDs | $10/7$ |
| Identical IDs, including reorderings | 0 |
| Disjoint IDs | 2 |

Counting edits can overstate the effect when swaps cancel. With a budget of
$K$ replacements at equal size, the bound is $2\min(K,m)/m$ if enough fresh
IDs are available. For nested rosters, using only $k$ understates it. Adding
a +1 pair to a single −1 pair moves lift by 1 with zero replacements.

## Why the endpoints are attainable

Orient the comparison from smaller to larger. In the larger mean minus the
smaller mean, the coefficient of a shared pair is $1/M-1/\min(m,n)\le 0$.
A smaller-only pair also has negative weight. The positive weights belong to
the $M-r$ larger-only pairs and sum to $(M-r)/M$. All weights sum to zero.
So for binary successes, the largest change in one arm is $(M-r)/M$.
This is the total variation distance between the two uniform distributions.

Set treatment to succeed only on the larger-only pairs and control to succeed
on every pair in the smaller roster, with control failing elsewhere. Both
one-arm bounds hold with equality in opposite directions. Exchanging arms
attains the opposite endpoint. This also covers ties in roster size.

If treatment and control use **separate rosters**, compute the overlap and
larger size across reports within each arm. The sharp bound becomes

$$
(1-r_T/M_T) + (1-r_C/M_C).
$$

Each arm can attain its endpoint independently, even when one grows and the
other shrinks. Constraints coupling outcomes across arms can reduce the maximum.

## Use and limits

From the repository root, pass stable, unique IDs to the exact calculator.

```python
from calibration.hermes_desk.cohort_drift.bounds import arm_bound, paired_bound

print(paired_bound([1, 2, 4], [1, 2, 3]))  # 2/3
print(arm_bound([1], [1, 2]) + arm_bound([1, 2, 3], [1, 2]))  # 5/6
```

Empty rosters and duplicate IDs are rejected. Log assigned and retained IDs,
outcomes, exclusions, reasons and rule versions. If the observed swing exceeds
the bound, at least one assumption or input is wrong. A swing inside it does
not establish that exclusions caused the change. Changed scores, nonuniform
weights and answers lost to an earlier deadline require separate analysis.

## Verification

```sh
lean -DwarningAsError=true calibration/hermes_desk/cohort_drift/CohortDrift.lean
python -m pytest tests/test_hermes_cohort_drift.py -q
```

[Lean 4.19.0](CohortDrift.lean) uses only `Std`. It models the partition into
shared, smaller-only and larger-only blocks after ID reconciliation. Shared
scores occur once per arm. Theorems `one_arm`, `paired` and `separate` bound
integer numerators after clearing denominators. Theorems `sharp` and
`separate_sharp` construct both endpoints for arbitrary block sizes.
Interpreting a numerator as a rate requires positive denominators.
ID reconciliation and the Python implementation are outside the proof.

[The tests](../../../tests/test_hermes_cohort_drift.py) independently enumerate
binary outcomes and compute the two means directly with exact fractions.
They check both extrema for all 225 ordered nonempty roster pairs on four IDs
(57,600 comparisons) and all 2,401 separate-arm roster quadruples on three
IDs (153,664 comparisons). These are author-run synthetic checks. They make
no claim about how often exclusions occur in Hermes or any live evaluation.
