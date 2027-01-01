# ANABASIS-025 · The Geometry of Historical Grounding

Can an intelligence discover which assumptions about its past deserve
trust when the evidence itself comes from that past?

[024](https://github.com/DeepNeuron/open-recursion/pull/495) supplied an
initial ceiling and a transfer network. Here **both the preparation and
the network are hidden**. Earlier endpoints can imply a preparation
bound before the reader sees the target. Every explanation of the
target can then share an event, even when the machine remains ambiguous.

[Hypothesis](../../hypotheses/H-9341.yaml) · [Preregistration](../../prereg/PRE-9341.yaml) ·
[Report](report.json) · [Result](../../results/RES-9341.yaml)

## Keep the target out of the premise

A machine distributes six tokens among A, B and C. Every episode resets
to the same unknown counts. The machine has an unknown subset of six
directed lanes between different bins. Each enabled lane can move one
token from a nonempty bin at most once per episode. Doing nothing is legal.

Three distinct sources report the final counts of earlier episodes. At
most one source can be wrong. There is no restriction on what it reports.

| Origin | A | B | C |
|---|---:|---:|---:|
| Left | 0 | 3 | 3 |
| Right | 0 | 2 | 4 |
| Middle | 2 | 2 | 2 |

**Archive alone.** At least one zero in column A is genuine. A has at
most two exits, so it started with at most two tokens. This conclusion
holds in all 243 surviving combinations of preparation and network.
We have established a premise of 024 without consulting the target.

**Now reveal the target (4, 1, 1).** A needed at least two arrivals.
It has only two possible entrances. B → A and C → A both occurred.
Eight laws remain, spanning three starting inventories and four graphs.
The following are two possible machines. Each row lists the lanes used
in order, and each machine can enable just the union of its listed lanes.

| Episode | Start (2, 2, 2) | Start (2, 1, 3) |
|---|---|---|
| Left | A → B, A → C | A → B, A → C, C → B |
| Right | A → B, A → C, B → C | A → B, A → C |
| Middle | Empty | C → B |
| Target | B → A, C → A | C → A, B → A, C → B |

**Allow two bad sources.** Start every episode at (4, 1, 1). The middle
record is explained by A → B then A → C. Discard left and right. The
target is now explained by doing nothing. This is an exact threshold.

**Change the provenance.** Replace the first two reports by two copies
of the left report from the same origin. One fault can now remove both
zeros. The reader collapses identical copies by origin and rejects
contradictory values under a single ID. Distinct IDs only make sense
when the error bound applies to those units. A shared failure can corrupt
several sources. No statistical independence is assumed.

## Two thresholds for each claim

A law w is a fixed start and graph. Let d(w) count the distinct archive
origins whose reports no legal run of w can produce. For a target y and
event E compute

* **f**, the smallest d(w) among laws admitting any trace ending at y.
* **a**, the smallest d(w) among laws admitting a trace ending at y
  that avoids E.

Use one more than the archive size for a missing minimum. With an
allowance of r bad origins, the claim is certified exactly when

**f ≤ r < a.**

Below f, the assumptions and evidence are inconsistent. At or above a,
an avoiding trace survives. A surviving alternative need only contradict
at most r sources. It need not be the most plausible story.

In the example with all six lanes permitted, f = 0 and a = 2 for each
arrival. Impose a four-lane ceiling and the interval shrinks to
**1 ≤ r < 2**. Both directions between A and each other bin are needed
to explain a zero and a four. That leaves no B–C lane to account for
the difference between the two zero records. A single faulty origin
restores feasibility, and a second removes the inference.

## What the archive can never establish here

* **An absent lane without a hardware limit.** If an optional lane can
  always be added, every old trace still works. Even a perfect archive
  of positive sightings cannot exclude that lane. A bound on the number
  of enabled lanes can change the answer.
* **Continuity of preparation from these records alone.** Let the target
  reset independently. Every surviving archive law can keep its graph,
  prepare the target as observed and use no lane. The shared preparation
  is a substantive premise, as are stable transfer rules, accurate
  target counts and an upper bound on bad origins.

A common preparation can be contradicted by incompatible data. Agreement
cannot by itself exclude a more permissive machine that changes its
preparation between episodes.

## Exhaustive comparison

There are 28 possible inventories, 64 graphs, 1,792 laws and 4,060
unordered three-origin archives with repetition. All 28 target states,
seven lane ceilings and four error allowances yield **3,183,040**
evidence cells. The frozen reader agreed with the replay on every cell.

| Lane ceiling | Errors allowed | Feasible cells | Movement required | Forced lane | Forced with multiple starts and graphs |
|---:|---:|---:|---:|---:|---:|
| 3 | 0 | 9,495 | 3,240 | 3,240 | 3,240 |
| 4 | 0 | 22,254 | 12,264 | 7,248 | 4,656 |
| 6 | 0 | 53,275 | 41,250 | 21,216 | 9,990 |
| 6 | 1 | 98,389 | 53,019 | 21,444 | 13,974 |
| 6 | 2 | 111,487 | 23,592 | 6,624 | 5,151 |
| 6 | 3 | 113,680 | 0 | 0 | 0 |

Why can a looser error allowance increase the number of certified cells?
Previously impossible observations become feasible. For a fixed feasible
cell, a relaxation can only remove mandatory events. With all lanes
permitted, **38,076 of 49,470** individual lane certificates at zero errors
disappear at one error. With zero errors, all 3,240 lane certificates at
a three-lane ceiling disappear if a fourth lane is allowed. For example,
the archive (0,0,6), (0,1,5), (0,2,4) with target (1,2,3) forces C → B at
three lanes. At four, movement remains necessary but no lane is common.

The [full table](report.json) separates archive-only results from joint
cells and lane instances. Each cell counts once. These are census counts
under a chosen enumeration, with no probability model.

## Verification boundary

[Grounding.lean](Grounding.lean) proves that the minimum number of origin
deletions is the mismatch count, the two-threshold criterion for an
arbitrary finite list of laws, the graph extension obstruction and the
independent reset control. [SixTokens.lean](SixTokens.lean) proves the
archive-only bound and both transfers from legal ordered traces. It also
gives a feasible witness in either order and the two-fault static witness.

The [Python reader](reader.py) uses cut inequalities and lane deletion.
[Replay](replay.py) enumerates all legal ordered paths, compares support
and event avoidance at every law and endpoint, and tries every choice of
retained origins. The implementations share indexing and author. Python
checks the counts. Lean does not certify the Python implementation.
This is an internal comparison with no external reproduction.

From the repository root with Python 3.12 and Lean 4.19.0 (Init only),

```sh
bash research/anabasis025/check.sh
python -m pytest tests/test_anabasis025.py -q
```

The script checks the frozen reader digest, reproduces the JSON byte for
byte, treats Lean warnings as errors and reports axiom dependencies.
