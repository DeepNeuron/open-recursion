# ANABASIS-012 · The Geometry of Provisional Identity

[011](../anabasis011/README.md) could identify a mechanism and still miss a
change of operator. Here we give the reader a different kind of evidence.
A past intervention can reveal which events passed a change forward into
the present. How far can that take us?

**The reader recovers an order of influence and a distribution over sets
of direct contributors.** An uncertain choice between A and B is different
from a history in which A and B both contributed. The distinction matters
even when every intervention in the archive is accurate.

[Hypothesis](../../hypotheses/H-9328.yaml) · [Plan](../../prereg/PRE-9328.yaml) ·
[Result](../../results/RES-9328.yaml) · [Counts](report.json)

## A case you can work by hand

Pulse A. B, C and the present respond. Pulse B. C and the present respond.
Pulse C. Only the present responds. All three earlier events are ancestors.
C has to feed the present directly. A and B could each also have a direct
connection. The intact chain masks those extra edges.

Give each allowed edge probability 1/4 independently before conditioning
on acyclicity. Now isolate A by keeping B and C low during its pulse.
Suppose the present still responds. Next isolate B and suppose it does not.

| Direct inputs | Full archive | A survives isolation | B fails isolation |
|---|---:|---:|---:|
| C | 9/16 | 0 | 0 |
| A and C | 3/16 | 3/4 | 1 |
| B and C | 3/16 | 0 | 0 |
| A, B and C | 1/16 | 1/4 | 0 |

The probability of A and C together moves from 3/16 to 3/4 to 1. A
reader that only allows one input would have reported C with certainty
after the archive and ruled out every history after the first isolation.

## What counts as continuity

A possible self here means **the set of earlier events whose outputs feed
the marked present event directly**. Other edges are marginalized. Zero
inputs means reset within the recorded system. More than one means a merge.
These are probabilities of sets, never percentages of personhood. This
definition deliberately asks less than whether a particular operator,
mind or subject persisted. A copied signal can be a genuine causal input.

There are three anonymous earlier events and one marked sink. The reader
gets event addresses, no timestamps, body identifiers or hidden schedule.
Acyclicity, a privileged present and a complete inventory of possible
relays are supplied. Each output copies the OR of its inputs. The baseline
is all low. An externally recorded pulse forces one vertex high. Its row
lists every other vertex that rises. A missing row is unknown. An empty
row is an observation. The archive and additional isolation experiments
are reliable and refer to the same mechanism. The reader does not alter
the past.

## What follows from the evidence

1. A pulse reaches exactly the descendants of its source. This recovers
   strict causal precedence. Two independent branches may occur in either
   clock order. Nothing here recovers duration, simultaneity or a spacetime
   metric. The direction of intervention is given.
2. Let A be all ancestors of the present and M its maximal elements among
   those ancestors. Each member of M must feed the present directly,
   otherwise an intervening event would be a later ancestor. Every vertex
   of A reaches some member of M or is itself maximal. Any direct donor
   set between M and A, inclusive, therefore gives exactly the same rows.
3. With k = |A − M| optional inputs there are 2^k possible sets. Every
   compatible configuration of the other edges permits both settings
   of each optional edge. Adding an edge into the sink cannot make a cycle.
   For edge probability p, an assignment with j optional edges present has
   posterior mass p^j (1−p)^(k−j). That prior dependence is a limit on what
   the data say. Correlated priors need a different calculation.
4. A binary tree distinguishing 2^k outputs needs depth at least k, even
   with adaptive questions. Isolate one optional source per test. Only
   that direct input can carry the pulse. This costs exactly k additional
   binary observations, excluding the archive.

## Frozen comparison

[Registration](https://github.com/DeepNeuron/open-recursion/commit/e3b6b775580503a37815442bee6e5fccdc6cfe5d)
preceded the [frozen implementations](https://github.com/DeepNeuron/open-recursion/commit/29d5f54c493fc449e99e49f789f374029d296800).
The [reader](reader.py) enumerates nine directed slots, rejects cycles,
and conditions by exact rational arithmetic. On complete rows it also
uses the closed form above. The [simulator](simulator.py) instead generates
forward edges over permutations, deduplicates graphs before weighting,
and propagates pulses. It checks precedence by intersecting all legal
schedules, letting the sink float to avoid inventing causal influence.
Both implementations have the same author. External replication is open.

The [panel](experiment.py) includes all 200 graphs, eight fragment masks
including empty and complete, and p in {1/2, 1/4}. Counts describe
enumerated cases, not population frequencies or independent trials.

| Check | Result |
|---|---|
| Fragment distributions vs forward grouping | 3,200/3,200 agree |
| Order vs unanimous precedence | 200/200 agree, 98 distinct orders |
| Complete and subsequent distributions vs graph conditioning | 772/772 agree |
| Final exact donor set | 400/400 across both priors |
| Zero, one or two isolations | 74, 66 and 60 graphs respectively, 186 probes per prior |
| Past has incomparable events | 104 graphs |
| Reset, one, two or three direct donors | 25, 75, 75 and 25 graphs respectively |
| At least one fork anywhere in the graph | 150 graphs |
| Full archive ambiguous | 126 graphs, all sensitive to prior choice |
| Restrict to at most one donor | 31 contradictions, 69 wrong singletons, 100 correct singletons |

Restoring missing rows lowered Gini impurity (one minus the sum of squared
probabilities) in 1,076 cases per prior and left it unchanged in 524.
No increases occurred on this panel. This is a descriptive result.

## Where the claim fails

A fork from A to B and C followed by a merge gives identical rows for
both orders of B and C. Inferring one privileged timeline would add
information. More seriously, replace a direct connection from A to the
present with a path through one unrecorded relay. Every visible row and
every isolation of visible alternatives can remain identical while the
true direct parent changes. A certain answer can be false outside the
assumed world. No posterior correction inside the closed family discovers
that missing vertex. The [tests](../../tests/test_anabasis012.py) include
this case, the fork, and a twin graph for every omitted optional probe.

## Reproduce

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run the following.

```sh
bash research/anabasis012/check.sh
python -m pytest tests/test_anabasis012.py -q
```

[Order.lean](Order.lean) proves the pulse interpretation and the full donor
interval assuming forward well-foundedness. [Odds.lean](Odds.lean) pairs
the optional worlds, verifies the weight identities, normalization and
revision, and checks the hidden relay obstruction. [Cost.lean](Cost.lean)
proves the general binary lower bound and an attaining decoder.
[link.py](link.py) generates 304 additional Lean examples checking graph
weight arithmetic, the closed form and decoding for every complete-row
group and supported donor set at each prior. The graph generator, mapping
to Lean inputs, finite enumeration and Python execution remain outside
the proof boundary.
