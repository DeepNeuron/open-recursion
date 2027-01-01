# ANABASIS-016 · The Geometry of Recoverable Forgetting

Can a reader discover what it can forget by asking what the world will
still remember? On seven sites, one remembered response suffices even
if a trace visibly disappears. If one trace can silently lie, exactly
three particular responses are indispensable. If measurements describe
a world that may have changed at one site, **even perfect access to the
entire present state cannot guarantee any missing past response.**

[Hypothesis](../../hypotheses/H-9332.yaml) · [Plan](../../prereg/PRE-9332.yaml) ·
[Results](report.json) · [Record](../../results/RES-9332.yaml)

## One memory swap

Consider proposal 191 from [015](https://github.com/DeepNeuron/open-recursion/pull/476).
All seven nonempty combinations of A, B and C were observed. The answer
was 1 exactly when C was active. [014](https://github.com/DeepNeuron/open-recursion/pull/473)
kept A=0, AB=0 and C=1. Now allow arbitrary answers, including answers
that violate the old explanation. Can we reconstruct the original data?

Suppose each pair of sites one input toggle apart left a trace saying
whether their outcomes differed. B has exactly two neighbors, AB and BC.
Suppose both traces touching B say “same” and every other trace is accurate.

* In the original history B=0. The B–BC trace is wrong.
* Change just B to 1. Now B–AB is wrong. Everything else still fits.

Both pasts agree on the three retained answers. Swap AB for B before
forgetting, with no increase in internal response storage. The new anchors
A, B and C guarantee exact recovery under **any** single wrong trace.
Keeping three arbitrary answers does not give that guarantee.

## What the reader learns

A site is a public address. An anchor is a site whose original Boolean
value stays in memory. An edge records a relative fact about two original
values. Pick the anchors using only the graph and fault budgets, before
seeing the values. This prevents the selection itself from encoding them.
The future [decoder](replay.py) receives the site list, the retained
site/value pairs, the fault model and the available readings. It returns
every compatible past. A singleton reconstructs the past. Multiple answers
require abstention. An empty set indicates inconsistent evidence.

Let S be any nonempty set of unanchored sites. Its boundary consists of
edges with exactly one endpoint in S. Allow up to m visibly missing
traces and t unmarked wrong ones. Exact recovery for every possible
past and permitted failure holds precisely when

$$
\forall\, \varnothing\ne S\subseteq V\setminus K,\qquad
|\partial S|>m+2t .
$$

Flip all responses in S. Only the boundary changes. A missing reading
can hide one disagreement. A silent error in each of two rival histories
can explain two. If the boundary is small enough, erase part of it and
divide the remaining disagreements between the histories. Conversely,
two indistinguishable pasts must differ on a set with just such a small
boundary. This is a minimum-distance argument applied to relative records.

With intact traces, an unanchored connected component can be flipped
in its entirety. One anchor per component fixes its orientation. On the
full graph no single edge disconnects it, so one visible loss is harmless.
A, B and C have degree two. Each must be kept under one silent error.
The remaining cuts have size at least three once those sites are fixed.

## Frozen experiment

[Registration](https://github.com/DeepNeuron/open-recursion/commit/a9ed28efb47f7b9e92414c04e1f5177501f0a6f4)
preceded the [freeze](https://github.com/DeepNeuron/open-recursion/commit/a6334664746e20879987f736f253dc008a4db8e7).
[Search](anchors.py) tests all anchor subsets of every nonempty induced
domain. It minimizes cardinality then numeric mask. Bit i−1 denotes site
i, with A, B, AB, C, AC, BC, ABC in order. Each [frozen](frozen.json)
row lists the minimum boundary for each submask in ascending order.
An asterisk means everything is kept. The four selected masks correspond
to budgets 0, 1, 2 and 3 in the inequality.

A second implementation constructs all histories, emits all allowed
readings and groups them by exactly what a future reader receives. This
checks the inverse problem without computing cuts. Same author across
implementations. The direct replay agreed on all **13,116 decisions**
(2,186 plans across six conditions), including every chosen minimum.
The last two conditions are controls with a preregistered keep-all prediction.

| World available at recall | Minimum of seven | Approved plans of 2,186 | Prior proposals of 278 |
|---|---:|---:|---:|
| Original, intact | 1 | 1,769 | 269 |
| Up to one visibly missing edge | 1 | 847 | 166 |
| Up to one silently wrong edge | 3 | 176 | 15 |
| Both fault budgets | 7 | 127 | 0 |
| No traces | 7 | 127 | 0 |
| Fresh, after zero or one site change | 7 | 127 | 0 |

The 127 keep-all plans are included in every row. There are 180 distinct
domain/anchor pairs among the 278 prior proposals. We regenerate them
from the committed 014 encoder after checking its selection digest, count
each proposal once, and test each fixed pair against **all** possible
labelings. Nine proposals fail even with intact traces. For example,
proposal 6 retains AB and ABC, leaving C isolated. No reading touches C.

The report counts distinct observations within each plan and condition,
deduplicating fault paths. Among 3,406,588 such observations, some allow
unique recovery under a plan that fails elsewhere. For example, in the
fresh control 162,606 are unique and 92,663 ambiguous. These are counts,
not probabilities. Today's decision requires a guarantee before tomorrow's
reading is known.

## Where the guarantee ends

For any omitted site, compare an all-zero past with one where only that
site was 1 and then changed to 0. Both have identical anchors and present
states. Every measurement of the present alone gives the same evidence.
A surviving trace of the past changes the premise. The model assumes
trusted anchor values, known addresses, known fault bounds and persistent
historical traces. It does not learn those physical facts. It discovers
which responses must be retained **conditional on them**.

The seven-site example assumes nine external binary readings, plus the
public map and the identity of any missing edge. A smaller internal memory
can therefore cost more total storage than seven raw answers. We measure
internal response slots only. Exact reconstruction preserves every later
question about the recorded table, with no promise about unrecorded
experiences, personal identity or any value beyond the table. No real
records were removed.

## Verification

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis016/check.sh
python -m pytest tests/test_anabasis016.py -q
```

[Recovery.lean](Recovery.lean) proves both directions of the boundary
condition for arbitrary graphs and natural budgets, existence of a
decoder by classical choice and the drift obstruction for any observation
of the present. [Seven.lean](Seven.lean) proves the exact seven-site
anchor characterizations for all four historical conditions using the
nine explicit edges. Lean does not verify the Python enumerator, its
aggregate counts or the assumption that the world retains such traces.
The replay script regenerates the plan and report, compares bytes and
checks the Lean proofs. [Tests](../../tests/test_anabasis016.py) also
exercise concrete collisions, recovered histories and all minima.
