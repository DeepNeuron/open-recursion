# Temporal Epistemic Metrology v0.1

Proposed descriptive, offline reference instrument. Provenance: ChatGPT
(GPT-6.2), requested by Deep Prasad, 2026-12-18; limitation origin unknown.
Synthetic known-answer tests are not empirical findings or participant
calibration. The instrument introduces no inference, training, model changes,
automated experiments, or operational permissions. B-0001 and OBJ-0001 remain
unchanged.

## Boundary retention

For a frozen, categorical trajectory at equally spaced observation slots,
let L be a positive integer lag in slots. On the subset of pairs with both
endpoints observed, compute empirical joint and marginal frequencies. All
entropies use base-two logarithms and the same paired sample:

    H(X) = -sum_x p(x) log2 p(x)
    I(X; Y) = sum_xy p(x,y) log2[p(x,y)/(p(x)p(y))]
    BRS(L) = I(X_t; X_(t+L)) / H(X_t)

Only observed positive joint counts enter the sum. The result is an
asymmetric, normalized descriptive estimate in [0,1]. It is undefined when
no complete pair exists or the paired source entropy is zero. A constant
target with nonconstant source yields zero, not undefined.

The Python report exposes the source and target marginals as `source_counts`
and `target_counts`. Each is a tuple of `(label, count)` pairs sorted by label.
Each side totals `complete_pairs` and is empty when there are no complete
pairs. Both are derived on demand from `joint_counts`. The
[Observatory JSON](../epistemic_observatory/README.md) keeps only the joint
counts for this breakdown. Sum the third column by the first label for
source counts or by the second label for target counts.

None marks a missing slot; observations are not compressed or imputed.
A pair crossing an unobserved intermediate slot remains eligible if both
endpoints exist. The caller must establish the common sampling cadence and
stable state labels: these are not inferred by the instrument.

The estimate is not corrected for finite-sample bias. Sparse categories,
short sequences, nonstationarity, common drivers, periodicity, aliasing,
and informative missingness can all mislead. Overlapping lagged pairs are
not independent, so an IID confidence interval would be unjustified. We
explicitly report uncertainty as not estimated, rather than inventing an
effective sample size or precision. Different lags can use different
complete pairs; comparing them is descriptive, not causal evidence.
High retention does not establish genuine memory, agency, consciousness,
or truth. Even alternating symbols can give a perfect score.

## Declared cycle motif persistence

A motif is a caller-specified simple directed cycle of dependency edges in
frozen [circularity graphs](../epistemic_circularity/README.md), including a
single-node self-loop. Rotation is canonicalized; reversing a directed
cycle changes it unless the resulting edge set is identical. Contradiction
edges are not dependencies. Extra edges do not change motif presence.

Each slot is true when all required nodes and edges are declared, false
when all nodes are declared but at least one edge is not declared, and
unknown when the graph or any motif node is missing. False is absence from
the supplied declaration, not proof of absence in reality. Report:

- Occupancy (a descriptive CPS variant): present slots / resolved slots.
- Lagged endpoint persistence: present at both ends / complete pairs with
  present starting slot.
- Counts of missing slots and pairs, including present starts with unknown
  targets. Unknowns are excluded rather than counted as absent.

Both fractions are exact and undefined when their denominator is zero.
Endpoint persistence allows disappearance and reappearance between endpoints;
it is not continuous survival, recurrence rate, proof of semantic closure,
or an independent evidential measure. Graph IDs and declared semantics must
be comparable across snapshots. No motif discovery or selection is performed.
Uncertainty is not estimated for the same dependence and missingness reasons
as above.

## Run

From repository root, Python 3.10+:

```python
from calibration.temporal_metrology.temporal import measure_retention
print(measure_retention(tuple("00110"), lag=1))  # four balanced joint cells, BRS = 0
print(measure_retention(tuple("01010"), lag=1))  # periodic, BRS = 1
print(measure_retention(tuple("aaaa"), lag=1))   # zero entropy, BRS undefined

r = measure_retention(("a", "a", "b", "x", "y", "y"), lag=3)
assert r.source_counts == (("a", 2), ("b", 1))
assert r.target_counts == (("x", 1), ("y", 2))
```

`python -m pytest tests/test_temporal_metrology.py -q`

No additional dependencies. The retention audit is linear in the number of
slots plus sorting the joint support; motif checks scan the explicitly
supplied snapshots. Both are modest, human-operated reference measurements,
not live telemetry or self-maintaining systems.
