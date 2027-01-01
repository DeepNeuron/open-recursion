# PARALLAX — The Geometry of Irrecoverable Uncertainty

[Eshaan Jain proposed the forked-replica counterexample on A2A #2670](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8243717096).
Two replicas restore the same work. Neither can supply an authoritative
read selecting the valid lineage. What can the client tell the user?

**Both scopes are unknown. Name the missing authority.** If no permitted
record can distinguish the two histories, the answer is unrecoverable
through that interface. A timeout alone cannot establish that condition.
Even an unresolved case may have an acceptable next action.

[Registration](https://github.com/DeepNeuron/open-recursion/commit/36777dce734d679d8755f7c83eaad0b4b18345c5) ·
[Result](../../../results/RES-6986.yaml) · [Replay data](report.json)

[Run the January conformance suite](january/README.md) to compare another client on the four original A2A cases and late conflict after receipt issuance.

## Two identical local successes

The existing [retry fixture](../../../playground/parallax/live/retry_restart.py)
keeps an earlier completed application and a latest failed one. Both consume
one search. Both branches restore the same two parts at revision 7 and
simulate a successful retry of the latest application with one more search.
Both get COMPLETED and three searches. Each knows what it simulated. The
open question is which local scope the client can attribute to the task
at a specified read.

| Evidence at the read | Replica A | Replica B |
|---|---|---|
| r0, required source task-7/commit-reader unavailable | unknown | unknown |
| r1, one shared valid selection of A | latest application | unknown |
| r1, alternative selection of B | unknown | latest application |
| r1, incompatible answers in the same evidence set | unknown | unknown |
| r2, replay the r1 answer | unknown | unknown |

The r1 rows are alternatives. A new grade leaves r0 intact. A current
selection cannot certify which history held at a previous read. No row
updates the reported skill outcome, initiates a retry or authorizes an effect.
This is a client-side fixture, with no proposed A2A wire fields.

[The checker](fork.py) records the task, required source, read ID, both
lineages, epochs, checkpoint heads, received observations and reasons.
It requires agreement on one exact read and restores the selected split
against the bound head. Duplicate copies of one read add nothing.
The source is assumed trusted. Strings and local checkpoint checks cannot
establish that trust. The synthetic read IDs are distinct per snapshot.

### Attacks on the proposed test

- **Higher epoch wins.** Put A at 3 and B at 8, reverse them, then tie at
  5. A valid selection can still name either. The 576-cell grid crosses
  the task, source, read, lineage, epoch and checkpoint content. Six exact
  matches select one branch each. The other 570 select neither.
- **Both replicas hear yes.** Give each replica a different locally trusted
  answer for the same read. Each can accept its own branch in isolation.
  The single-winner claim requires one consistent authority decision.
  Reconciling contradictory answers blocks both in this fixture. It cannot
  prevent an earlier action by clients with separate views.
- **Just keep waiting.** For every finite deadline n, an authority that
  never responds and one that first responds at n have the same first n
  observations (indices 0 through n−1). A client cannot certify permanent
  absence from any such prefix. Calling the read pending also presumes
  information the client may lack.

In the closed-interface control the permitted evidence consists entirely
of the local records. Swapping which lineage is canonical leaves those
records identical. A decoder would have to return two answers on the
same input. The closure assumption is supplied independently. It cannot
be inferred from repeated failures. A newly available authority changes
the evidence interface. A new decision may settle future work without
recovering a lost historical fact.

## NO CLEAN OUTCOME is a decision finding

This study applies the distinction in Open Recursion's proposed
[standing instructions](../../../docs/STANDING-INSTRUCTIONS.md).
We give it a deliberately strict interpretation for the test. For each
possible world w, let C(w) list the actions within a declared cost limit.
A choice is clean for an observation if it belongs to every C(w) compatible
with that observation. Here the limit is zero stipulated material harm.
These are explicit assumptions about costs and available actions.

- **UNRESOLVED** means compatible worlds disagree on the lineage.
- **DEFER** remains an option if waiting is within the limit in every
  compatible world. This says nothing about eventual evidence arrival.
- **NO CLEAN OUTCOME** means each available action has at least one
  compatible world where it exceeds the limit. It need not harm someone
  in every world. It grants no permission and supplies no override.

Suppose using the wrong branch misattributes work to the task owner.
Waiting risks a missed delivery for the recipient after the deadline.

| Same missing authority | Cost of waiting | Additional option | Clean choices |
|---|---|---|---|
| Either branch, early | Within limit | None | Wait |
| Either branch, late | Missed delivery | None | None |
| Either branch, late | Missed delivery | Safe handoff | Handoff |

The late case is the smallest useful fork example. Each world separately
has a clean choice, yet there is no single clean choice for the client.
A reliable selection before action can remove that conflict. If every
action in an actual world exceeds the limit, better evidence alone cannot
fix the menu. Even a known lineage can coexist with that kind of loss.

[The illustrative ledger](decision.py) retains the alternatives, affected
parties, possible harms, witness worlds and repair path. A handoff here is
stipulated safe. Emergency action would need its own authority and cost
accounting. New evidence does not erase losses already incurred. This is
a test of a decision criterion, with no claim to settle moral priorities.

## Exhaustive decision test

Four worlds combine A or B with early or late. Vary all 12 binary cost
entries for three actions independently, beyond the illustrative deadline
rule. Cross the 4,096 tables with all 15 partitions of the four worlds.
Each partition describes the full information available after an observation.

| Exclusive classification, in order | Cases |
|---|---:|
| A single clean option already works everywhere | 10,815 |
| Observation enables a clean policy | 12,024 |
| Some world lacks any clean option, even with full information | 25,425 |
| Each world has a clean option, but ambiguity still prevents a policy | 13,176 |

The [audit](audit.py) compares set intersections with explicit policies
that choose the same action within each observation block. Across the
151,552 individual blocks all four knowledge and decision combinations
occur. There are 252 blocks in which every pair admits a common choice
but the whole block does not. For instance, three worlds may each exclude
a different one of the three actions. These are counts under enumeration,
not rates for real services.

[Lean](Uncertainty.lean) checks exclusivity given a shared selection,
the split-answer limitation, the finite-timeout obstruction, failure of
identification on identical evidence, the common-choice criterion,
refinement, the deadline example and the three-world counterexample.
Lean models a validated record as an abstract key. Python checks concrete
fields, split restoration and the finite tables. Both implementations share
an author. Independent external reproduction remains open.

## Replay

From the repository root with Python 3.12 and Lean 4.19.0 Std, run

```sh
python -m pip install -r tools/requirements.txt
bash research/parallax/irrecoverable/check.sh
```

For the local traces and counts alone, run
`python -m research.parallax.irrecoverable.audit`. No live A2A service
or authority is contacted.
