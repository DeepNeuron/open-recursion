# The cost of a hard constraint

[H-6918](../../../hypotheses/H-6918.yaml) · [PRE-6918](../../../prereg/PRE-6918.yaml)
· [RES-6918](../../../results/RES-6918.yaml) · [All cells](census.json)

## A decision version of sufficient memory

Fix a free view v. Before compression the encoder sees a record e.
A history s may include facts lost before e was written. A policy p is an
admissible continuation, including any allowed future measurements.
Declare an acceptable set A(s) for each history, for instance all policies
with regret at most r and no forbidden outcome. The usable set for (v,e)
is the intersection of A(s) over all histories with that view and record.

**Exact feasibility with k labels.** For each view, at most k policies
must hit every usable set. Necessity follows by listing the decoder's
outputs. Conversely encode the index of any policy in the menu that
works throughout the observed cell. An empty usable set is an acquisition
failure even with unlimited labels. Different views can reuse labels.
[Decision.lean](Decision.lean) proves this equivalence with an indexed
menu and a common label type. Policies used for one view must be available
together. A global restriction tying menus across views must be enforced
separately.

For a fixed view and full acquisition, the deterministic minimum expected
loss is the minimum over menus of at most k policies of the weighted sum
of the cheapest entry in each row. For partially observed rows, first
aggregate loss for each policy within a record, then minimize. Minimizing
before aggregating could let the decoder see hidden information.
For a fixed policy family and loss, the cost of forgetting is the
difference from the optimum with the original information. Refining a code
cannot raise the optimized loss if the old policies can still be used.
A *fixed* reader can of course misuse the extra information.

Shared acceptability need not be an equivalence relation. With acceptable
sets {A,B}, {A,C}, {B,C}, every pair can share a policy but the three cannot
share one. A graph of conflicting pairs alone misses the three-way constraint.

## Registered enumeration

All ordered four-history, three-policy tables with equally weighted rows,
entries in {0,1,2} and at least one zero per row. All histories share one
view, and all are distinguishable at encoding. A 2 is designated severe.
Each row has 27 − 8 = 19 choices. Repeated rows remain in the census.
There are 130,321 tables and three budgets per table.

[census.py](census.py) first enumerates policy subsets and takes row minima.
The second method directly enumerates all 81 assignments of policies to
histories, charging the number of distinct assigned policies. It compares
minimum total, minimum peak and the lowest peak among total minimizers.
A **strict conflict** requires that every mean minimizer incur a 2 and
that some decoder avoid all 2s. A bad tie alone does not count.

| Labels available | Zero loss possible | Strict conflicts |
| ---: | ---: | ---: |
| 1 | 19,441 | 3,444 |
| 2 | 110,353 | 0 |
| 3 | 130,321 | 0 |

There were zero discrepancies over 390,963 budget comparisons. In 3,300
strict cases the minimum total is 2 and in 144 it is 3. The 768 tables
passing every pair test without a common zero policy furnish the other
registered witness. These frequencies have no sampling interpretation.

Independent arithmetic checks on the label histogram:

- One label works in 3×9⁴ − 3×3⁴ + 1 tables by inclusion-exclusion on
  all-zero columns.
- All three are necessary exactly when every policy has a row for which
  it alone attains zero. This gives 19⁴ − 3×15⁴ + 3×11⁴ − 7⁴ = 19,968.
  The remaining 90,912 need exactly two.
- A pairwise trap cannot contain a singleton acceptable set. All three
  two-element sets must occur. The fourth row is full or repeats a
  two-element set. Counting the two possible positive entries on each
  two-element row gives 24×2³ + 36×2⁴ = 768.

## Why the zero at two labels occurs

These **post-census** bounds use equal weights, deterministic policies,
an available zero in every row, severe cost 2 and safe costs 0 or 1.
Let k ≥ 1 denote labels, not bits. A strict conflict implies that every
safe menu costs at least 3 in total. A severe assignment costs at least 2,
and a safe assignment tying the optimum would defeat strictness.

**Exactly k+1 policies require at least k+3 rows.** Enlarge any smaller
menu to k policies. Each full menu omits one policy. A safe omission
must cost at least 3 and therefore has at least three positive rows.
Each of the other k omissions must cost something. Its positive rows
must have the omitted policy as their only zero, so the supports of
different omissions are disjoint. [Threshold.oneOmission](Threshold.lean)
formalizes this count from the stated omission costs and oracle condition.

The bound is sharp. For each of the first k policies give it one exclusive
zero row with all other entries 2. Give the final policy three exclusive
zero rows with all other entries 1. Dropping a first policy costs 2 and
dropping the last costs 3 safely.

**With arbitrary policy menus at least k+2 rows are needed.** Up to k rows
can get their own zero policies. With k+1 rows, any safe k-label decoder
must share a policy on a pair of rows. Keep this pair at cost at most 2
and spend a separate zero policy on every other row. The resulting safe
solution costs at most 2, contradicting strictness. [Threshold.anyMenu](Threshold.lean)
proves this via a list construction, allowing repeated histories.

For k ≥ 2 the last bound is sharp. Here is a four-row example with two
labels and four policies, found by searching beyond the registered panel.

| History | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | 1 | 1 |
| 2 | 0 | 2 | 1 | 2 |
| 3 | 2 | 0 | 1 | 2 |
| 4 | 2 | 2 | 2 | 0 |

The sole safe pair C,D costs 3. A,B costs 2 with a severe fourth row.
For larger k add k−2 duties, each requiring a unique extra policy to
avoid 2. Its own loss is zero. All cross entries involving a new duty or
policy are 2. Every safe menu must pay for those duties, leaving the
original two labels. For k = 1 a strict conflict needs at least three
rows, realized by columns (0,0,2), (1,1,1), (2,2,0).
The Python tests check the two parameterized constructions through k = 10
and every single-row deletion. The general constructions are paper
arguments. Lean proves the lower bounds from their named hypotheses.

**Stress the assumptions.** With weights 9:1 and columns (0,2), (1,0),
one label already forces a strict conflict on two histories. The totals
are 2 versus 9. If policies may randomize, mixing severe choices can
lower the peak *expected* loss without excluding a severe realization.
The hard constraint here excludes that realization. The census uses no
mixtures and evaluates no broader policy class.
