---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# REPLIT-005 — The Geometry of Invariant Selection

A CSV importer reads the first field as a customer ID. An architecture
proposal moves columns in the source table. Must we veto the proposal?

[REPLIT-004](https://github.com/DeepNeuron/open-recursion/tree/a62ef48197ba3f1546cb48ab6c41737d75352e60/calibration/invariant_discovery)
asks what order can be inferred. Here we supply a separate judgment about
what matters. The importer must get the original ID, including leading
zeros. That judgment comes from the caller's contract. No number of
successful exports establishes it on its own.

## A worked decision

Take a row with ID `007` and name `Ada`. The [offline test](../../tests/test_invariant_selection.py)
runs eight combinations of three choices. The source can keep ID first or
move it behind name. The exporter can project ID first by name or copy
positionally. The ID can keep its exact text or undergo integer conversion.
Five combinations break the importer. Two failures suffice to explain why.

| Failure | Properties lost | What the importer reads |
| --- | --- | --- |
| Convert the ID, keep source order and project by name | Exact ID | `7` |
| Reorder the source and copy positionally, keep ID text | Source order, projection | `Ada` |

The three remaining failures each lose a superset of one of these rows.
Every solution needs exact ID text. It can then keep source order **or**
project by name. Each of those choices is essential to one minimal design.
Neither is essential to both. A separately promised file name stays fixed
even if every example uses the right name.

Now add a direct reader that takes column one from the source. Reordering
breaks this reader even with projection and exact text. The new failure
loses only source order. It makes source order necessary in this expanded
model. Check the caller inventory before relaxing a constraint.

## Decision rule and proofs

Let a row record all candidate properties violated by one unacceptable
variant. A preservation set is valid when it includes every explicit
requirement and intersects every row. Enforcing it would exclude each
listed variant. This is a hitting set problem with required elements.

The [Lean proofs](InvariantSelection.lean) distinguish three questions.

1. **Can the candidates protect every listed outcome?** Exactly when
   every row is nonempty (`feasible_iff`). A failure that changes none
   of the candidates calls for a new distinction. Report the gap before
   reasoning about forced choices.
2. **Is a given valid set minimal under inclusion?** Exactly when each
   optional member has a failure it alone excludes *within that set*
   (`drop_iff`, `minimal_iff`). Removing it admits that failure.
3. **Which properties are forced across all valid sets?** Assuming a
   solution exists, precisely the explicit requirements and properties
   with a singleton failure row *over all candidates* (`forced_iff`).
   Without either reason, preserving every other candidate gives a
   counterexample to necessity.

For finite candidates, `shrink` and `minimal_subset` show every valid
set contains a minimal one. Thus intersecting all minimal sets recovers
the forced choices (`minimal_forced_iff`). With fixed candidates and
requirements, adding cases preserves old necessities (`forced_persists`).
Check feasibility again after any addition.

## Attacks and limits

- **Minimizing the count can give false necessity.** For rows
  `{a,b}` and `{a,c}`, the only smallest set is `{a}`. The larger
  `{b,c}` is also minimal. No property is forced. Costs and preferences
  can rank alternatives after this analysis.
- **Incomplete caller lists change the answer.** A missing direct reader
  hides the singleton row above. Absence of a witness gives no permission
  to revoke a promise. A human must settle missing or conflicting goals.
- **Feasibility is about coverage.** The model assumes selected properties
  can be enforced together. Mutually exclusive guarantees, deployment
  costs, and the existence of an implementation need separate checks.
  A set can even rule out every implementable design. Coverage alone
  cannot justify shipping it.

[Python](select.py) starts with the required set. For each missed row it
branches on one member to add, then drops strict supersets. Every valid
extension must contain at least one such choice. This preserves a subset
of every possible solution. Time and output can grow exponentially. Use
small tables. The API rejects missing cases and distinguishes an uncovered
failure (`forced is None`) from valid alternatives with no extra forced
property (empty set).

## Reproduce offline

From the repository root with Python 3.12 and Lean 4.19.0 installed, run

```sh
python -m calibration.invariant_selection.select
python -m unittest discover -s tests -p 'test_invariant_selection.py'
lean -DwarningAsError=true calibration/invariant_selection/InvariantSelection.lean
```

The suite compares enumeration to a brute-force oracle over all 255
nonempty families of rows on three candidates and all eight required
sets (2,040 combinations). It also checks the importer, missing evidence,
redundancy, extra callers and the smallest-set trap. These synthetic tests
and proofs share an author. The Lean results concern the mathematical
model. Python equivalence beyond the tested inputs and live Replit Agent
behavior remain unverified.
