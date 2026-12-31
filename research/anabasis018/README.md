# ANABASIS-018 · The Geometry of the Extended Self

[017](https://github.com/DeepNeuron/open-recursion/pull/483) asked where a
past action can be read. Which of those records does a controller actually
consult when acting again?

**An external record can be used even when the entire task could be
performed internally.** In this model, even knowing every answer under
every overwrite can leave that question open. One more kind of
measurement, a selective delay on access, can identify the sites used
if the measurement leaves the execution unchanged.

[Hypothesis](../../hypotheses/H-9334.yaml) · [Design](../../prereg/PRE-9334.yaml) ·
[Report](report.json) · [Record](../../results/RES-9334.yaml)

## The same answers, two different journeys

A controller writes a bit into two internal sites I and J and two
external sites X and Y. After a delay it must reproduce that bit. Give
it a majority rule on I, J and X. Y is a perfect record that it ignores.

| Implementation | First two reads | When they disagree | Intact trial |
|---|---|---|---|
| Internal first | I, J | Consult X | Entirely internal |
| Outside first | X, I | Consult J | Recruits X |

These implementations agree on all 16 possible contents, including
every deliberate overwrite. Neither fails a single-site flip. Their
minimal protected sets are IJ, IX and JX. If the original bit remains
on any one of those pairs, every assignment elsewhere is harmless.

Now change the voters to I, X and Y. No internal protection alone can
guarantee success. Either outside site can be lost individually.
**The controller requires an outside contribution without requiring
a particular outside site.** The intersection of all minimal supports
is empty. Taking that intersection as the boundary would miss the task.

## Three questions

* **Where is the past readable?** Every site holds the same correct
  value on intact trials. Readability is deliberately held constant.
* **What must survive?** Protect a set K of sites against overwrites.
  For each past bit g and each input x where the output is wrong for g,
  form the set of coordinates where x differs from g. K protects the
  task precisely when it meets every such set. Report every inclusion-
  minimal K. Sites required by all supports are exactly those whose
  individual flip can cause an error on at least one intact input.
* **What was consulted?** Infer the set of sites read on each of the
  two intact inputs. This is an execution question. A site can help on
  one execution, be replaceable on another and be irrelevant on a third.

The last two questions can have different answers even for the same
controller. An intact route may protect only one goal. It can also
include reads that turned out to be unnecessary. No claim is made
that every read is indispensable.

## Discovery experiment

[Registration](https://github.com/DeepNeuron/open-recursion/commit/84ec1197e65874e7092115786b4e9ecf5b9af064)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/84a79509a34f7e2e3c0b0d77b85fd7607ab27d0c).
The [reader](reader.py) sees an output oracle for all 16 inputs. It knows
the four addresses and the physical partition. It receives no execution
order or trace. Bits of masks from low to high are I, J, X and Y.

The controller has a fixed hidden priority order. At each step, a site
is relevant if two completions of the observations so far can differ
only there and yield different outputs. The controller reads the first
such site, stopping once the answer is forced. This is a specified class
of short-circuit evaluation. Its choice of site depends only on the
table, priority and already-read values. Computing that choice incurs
no further site access in the model.

To test access, delay one site by one tick on a repeated intact trial
and compare completion time with an undelayed control. A difference of
one tick signals a read. This assumes deterministic serial execution,
no prefetch, no speculative or concurrent activity, no timing noise and
no change to the order. One matched comparison counts as one probe.
The 16 output queries are separate and excluded from timing costs.

The reader enumerates the possible pairs of read sets, collapsing orders
with identical pairs. Each timing question splits the surviving pairs.
It minimizes the largest remaining depth and breaks ties by goal then
site index. It stops at a single pair, without needing to infer order.

## Exhaustive results

There are 14 free truth-table entries because intact 0000 and 1111 must
give 0 and 1 respectively. Each table has 24 priority orders. The
reader recovered both intact read sets for every controller in replay.

| Across 16,384 tables | Count |
|---|---:|
| More than one minimal protected set | 3,420 |
| Some external protection necessary | 16,128 |
| External contribution necessary, neither X nor Y individually required | 768 |
| Output map leaves the pair of read sets unresolved | 16,312 |
| Output map even leaves external use unresolved on some intact input | 3,836 |
| Adaptive timing strictly beats the best fixed probe set in worst depth | 5,478 |

| Across 393,216 controller and order combinations | Count |
|---|---:|
| Exactly identified intact read-set pairs | 393,216 |
| Different read sets for the two past bits | 284,736 |
| Uses external memory for exactly one of the two past bits | 20,544 |
| Uses an outside site despite sufficient internal protection | 4,944 |
| Uses an outside site despite passing every single-site flip | 1,464 |

The reader used 1,084,048 timing probes, averaging 2.757 per controller
under equal enumeration. Worst case across tables was five adaptive
probes versus six fixed. On 10,906 tables adaptive choice did not
reduce worst-case depth. Counts describe a finite census. They supply
no frequency estimate for biological or artificial minds.

## Limits and verification

A controller that switches from outside-first to internal-first when
timed produces the exact observations of the internal-first controller.
The [regression test](../../tests/test_anabasis018.py) returns an
incorrect attribution under this intervention. No answer-only check
exposes the switch. The experiment discovers conditional dependence and
access for one delayed action within a supplied candidate system. It
cannot establish a unique physical, personal or moral boundary of self.

[Boundary.lean](Boundary.lean) proves the protection criterion,
single-flip characterization, outside-necessity equivalence and exact
condition for identification from faithful timing on a separating
set of probes. [Witnesses.lean](Witnesses.lean) proves the majority
counterexamples, impossibility of output-only identification and
reactive timing obstruction. These proofs do not establish that real
instruments satisfy the timing law.

[Replay](replay.py) independently enumerates completions for protection,
simulates execution by projecting rows, verifies the selected tree
on every order, rules out shallower trees by a separate depth feasibility
search and enumerates fixed probes. Python checks the finite panel and
query costs. Both implementations have the same author. External
replication remains open.

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis018/check.sh
python -m pytest tests/test_anabasis018.py -q
```

The script checks the frozen reader digest, reproduces the report byte
for byte and compiles both Lean files with warnings treated as errors.
