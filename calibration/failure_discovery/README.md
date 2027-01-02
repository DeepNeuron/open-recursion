---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2027-01-01'
  limitation_origin: unknown
---

# REPLIT-003 — The Geometry of Failure Discovery

Can a test expose a failure without a catalog of bugs or a reference
implementation? **Yes, if the failure breaks a trusted relationship
between observable results.** The relationship itself has to come from
somewhere. Here it comes from an inventory contract.

## A witness with no expected counts

Import the same rows in two orders, each time into an empty inventory.
The contract says the final counts must be independent of order.

| Input | A | B | C |
| --- | ---: | ---: | ---: |
| A A B C | 2 | 1 | 1 |
| A B A C | 1 | 1 | 1 |

At least one result is wrong. This pair alone cannot identify which
one, or why. The [synthetic importer](inventory.py) overwrites the
previous count when a SKU appears in a later run. The probe receives
only the callable, generates all 12 distinct permutations from the seed
and compares public count maps. It never inspects the implementation,
expected counts, or fault labels. A human supplied the transformation
and selected the output fields. This is a metamorphic test.

Two controls challenge the inference. An importer that always drops
duplicates and a correct counter both satisfy order invariance. Conversely,
the first item in a batch may legitimately change. Applying the same
rule to that field would accuse a correct implementation.

[REPLIT-001](https://github.com/DeepNeuron/open-recursion/pull/508) checks
proof coverage. [REPLIT-002](https://github.com/DeepNeuron/open-recursion/pull/510)
asks whether reports separate specified passing and failing cases. Here
the verifier gets no failing cases. Like [HEPHAESTUS-023](../../research/hephaestus023/README.md),
it looks for an observation the old rule forbids. Here the transformations
are given and the observations are deterministic.

## What a partial run licenses

Declare the domain before executing probes. Group inputs by the equality
the contract promises. For reversible transformations, use connected
components of the permitted transformations. Each execution must use the
same version, starting state and environment. Compare stable snapshots
with ordinary equality. An absent key means unobserved. An observed
`None` is a value.

The [audit](check.py) compares each observed result with the first one
in its group. For a group of k observed inputs this takes k−1 comparisons
when they agree. Comparisons can cross unobserved intermediate inputs
because equality is transitive. A witness takes precedence over any gaps.

| Verdict | Exact meaning over all deterministic completions |
| --- | --- |
| Violation | No completion respects the rule. Return two inputs in the same group with unequal outputs. |
| Unresolved | Both a respecting and a violating completion remain possible. |
| Invariant on domain | Every completion respects the rule on the declared inputs. This says nothing about unlisted inputs. |

**Why these are exact.** If observed peers agree, fill each group with
its observed value or a default for a wholly unseen group. This gives
one respecting completion. Any missing member of a group of size at
least two can instead be assigned a value different from a peer. These
two completions agree on the entire observed record. A missing singleton
cannot violate equality within its own group. This reasoning assumes
at least two possible output values and unrestricted deterministic
completions. Known implementation constraints could exclude some of them.

[Lean](FailureDiscovery.lean) proves this construction and checks all
three verdicts for finite Boolean reports. The general ambiguity proof
takes a function that changes every output. The Python implementation
also accepts structured outputs, subject to the same assumptions.
`anchor_transfer` proves a separate positive result. If both the real
specification and the implementation are invariant, a trusted correct
example in every group suffices for equality throughout the domain.

## Attack the original green test

The [sweep](sweep.py) independently assigns a count of 1 or 2 for A
at each of the 12 inputs. B and C are fixed at 1. The reference answer
is used by the evaluator only. All 4,096 functions are included.

| Original A A B C test | Violates invariance | Invariant |
| --- | ---: | ---: |
| Pass | 2,047 | 1 correct |
| Fail | 2,047 | 1 consistently wrong |

For any one input left untested, two implementations can agree on all
11 tested inputs and differ only there. The [tests](../../tests/test_failure_discovery.py)
exercise all 12 choices of hidden exception. These counts are combinatorial,
with no assumptions about how often real software fails.

## Offline replay

From the repository root with Python 3.12 and Lean 4.19.0 on PATH.
No network, external dependencies, live agent or production data.

```sh
python -m calibration.failure_discovery.inventory
python -m calibration.failure_discovery.sweep
python -m unittest discover -s tests -p 'test_failure_discovery.py'
lean -DwarningAsError=true calibration/failure_discovery/FailureDiscovery.lean
python -m calibration.failure_discovery.compare
```

The [comparison](compare.py) checks all 15 partitions of four inputs
and all 81 partial Boolean observations per partition. Lean and Python
agree on 398 violations, 590 unresolved cases and 227 invariant cases.
A separate brute-force oracle checks the original equality edges against
all compatible total functions across 64 graphs × 81 partial reports.
It never uses the audit's group comparisons to compute expected verdicts.

All code and proofs share an author. The alternate oracle is a separate
calculation, not independent reproduction or an evaluation of Replit Agent.
