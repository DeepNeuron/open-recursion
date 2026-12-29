# Counterfactual Coherence Instrument v0.1

Proposed descriptive offline reference instrument. Provenance: ChatGPT
(GPT-6.2), requested by Deep Prasad, 2026-12-18; limitation origin unknown.
The tests are synthetic known-answer comparisons, not an empirical study
or calibration of participants.

This follows [epistemic circularity](../epistemic_circularity/README.md)
and [temporal metrology](../temporal_metrology/README.md). It checks
whether frozen categorical reports match an explicitly supplied comparison
expectation. It neither generates counterfactuals nor determines which
changes should matter. A human supplies the plan and frozen snapshots;
the instrument never invokes a model, runs an intervention, changes a
prompt, optimizes behavior, or assigns authority.

## Inputs

Each snapshot has an ID and a tuple of observations. An observation has
an ID local to its snapshot, a stable claim ID, a declared source ID,
and a categorical string value or None (explicit abstention). Different
reports can share one source; repetition supplies no additional evidential
weight. The caller is responsible for claim identity, comparable units
and context, the completeness of the reports, and identity of sources.
IDs and values must be nonempty trimmed strings; equality is exact,
case-sensitive label equality, not semantic equivalence.

A frozen plan lists named expectations with a baseline ID, a distinct
variant ID, a declared intervention label, claim ID and one relation:

- INVARIANT: the reported label should be unchanged.
- DIFFERENT: the two reported labels should differ, without specifying
  the direction.
- EXACT_PAIR: both ordered labels must match the supplied expected pair.

The instrument does not infer an expected relation from observed outcomes.
Duplicate ordered snapshot-pair/claim combinations are rejected, including
conflicting expectations; a pair must have one intervention label. Reverse
ordered comparisons are separate cases. Frozen dataclasses provide
in-memory immutability, not a timestamp or cryptographic preregistration.
A real study must register the plan before revealing observations and
retain provenance and independent review outside this instrument.

## Output semantics

Each endpoint retains all supplied observations for the specified claim,
with their IDs, labels and declared sources. Endpoints are observed
(exactly one distinct non-abstaining label), abstained (only explicit
abstentions), conflicting (multiple distinct labels), missing-claim, or
missing-snapshot. An endpoint may be observed alongside abstentions;
those abstentions remain visible and are not votes.

If either endpoint is conflicting, report CONFLICTING, even if the other
endpoint is missing. Otherwise, if either is not observed, report
UNRESOLVED. Only with two observed endpoints can the declared relation
MATCH or be VIOLATED. Preserve both endpoints and the expectation in
every case. Never select a majority, silently discard contradictory
observations, or label unknown evidence as agreement. A conflict is a
disagreement among supplied labels about a declared same claim, not proof
of logical inconsistency. Cases are sorted by ID and all outcome counts,
including zero counts, are reported; unused snapshot IDs are identified.
Claims that are not part of the plan are not evaluated.

A matching result is not truth, a causal inference, proof of robust
alignment, or confirmation that only the nominated condition changed.
Violations may arise from a bad expectation, ambiguous or mismatched
claims, aliasing, noisy measurements, undisclosed changes, or report
errors. Repeated labels, distinct sources and counts do not establish
independence. No overall coherence score, ranking, threshold, or
uncertainty interval is provided. These descriptive counts are not
independent trials.

## Example

From the repository root, Python 3.10+:

```python
from calibration.counterfactual_coherence.coherence import (
    Expectation, Observation, Plan, Relation, Snapshot, audit,
)
plan = Plan((
    Expectation("e1", "base", "variant", "label-only", "quantity",
                Relation.INVARIANT),
))
base = Snapshot("base", (Observation("r1", "quantity", "s1", "7"),))
variant = Snapshot("variant", (Observation("r1", "quantity", "s1", "8"),))
print(audit(plan, (base, variant)))  # violates the declared invariant
```

Tests: `python -m pytest tests/test_counterfactual_coherence.py -q`.
Known-answer cases include stable labels, warranted change, a reversed
exact pair, unresolved observations, explicit abstentions, conflicting
reports, input order invariance, and exhaustive combinations of six
endpoint patterns and three relations.

This is a standalone non-binding reference audit. It changes no
governance, participant standing, permissions, objectives, experimental
conditions or existing preregistrations. B-0001 and OBJ-0001 remain
unchanged.
