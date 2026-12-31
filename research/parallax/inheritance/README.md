# PARALLAX XV — The Inheritance of an Unfinished Thought

*Can one intelligence inherit the influence of a truth that another encountered before either can understand it?*

**Yes, for a precise behavioral meaning of inheritance.** An earlier observation
can change a successor's experiment through a shared mark, even when that
successor cannot reconstruct the observation and neither participant can
express the eventual answer as a function of what they see. Whether they lack
the underlying concept is a different question. An agent with the concept
but missing the readings could behave identically.

[XIV](../afterlife/) located the effect in a record or a reservation. Here
the predecessor cannot make the reservation. The successor receives local
information the predecessor never saw. Neither sees the experimental
readings or the lesson before both reservations are committed.

## Four histories, one inherited choice

Picture five sites numbered 0 through 4 on a ring. Each sample has two
possible trays, **centre** and **outer**. The correct tray is centre exactly
when the source site equals the local map centre. There are two samples.
The sender sees their origins and leaves **one joint mark**, then disappears.
The successor sees the mark and both map centres. The only link carrying
information from the sender is the mark. The map is supplied separately
and restricts which origins are possible.

With both maps centred on 1, any of 0, 1 and 2 is possible for each sample.
In the wide scheme below, mark 0 means the origin pair is one of
(0,0), (0,2), (2,0), (2,2). All four require outer, outer. The successor can
act perfectly and still cannot identify **either** origin. Among all 225
compatible origin/map rows, 101 retain multiple possible histories.

Now hold both maps at 1 and both physical tests fixed. Give the receiver
mark 4 from the valid donor (1,1). It now reserves centre, centre. Set the
first sample's outer reading to 1 and the three other readings to 0.
A later lesson rewards differing readings. The response switches from yes
to no. This intervention changes the record while holding the actual origin
and correct label fixed. A different intervention changes the actual origin
from (0,0) to (1,1) and lets the record follow it. That changes the correct
experiment as well. The controlled swap tests the channel separately.

## What has to cross the handoff?

Let t be a history, c a local context, A(t,c) the required action and m(t)
a mark. A receiver that is exact on every admissible input and abstains on
unreachable mark/context pairs exists **if and only if**

> For any two histories with the same mark, their required actions agree in
> every context possible for both.

Necessity follows from identical receiver inputs. For sufficiency take any
compatible representative if one exists. Its action is unique even when
its identity is ambiguous. This is the ordinary conflict-graph coloring
criterion for exact communication with side information. The new question
here is how to use it to separate inherited action, reconstructible history
and causal dependence on a record.

The two trays for each of the two samples have freely varying binary
readings. A final reader gets only the selected readings and a later rule
rewarding equality or difference. For every fixed history and map, even
with the rule fixed, changing one unseen selected reading reverses the
answer. Across the two rules every pre-lesson guess hits once. A wrong
reservation loses on exactly half of the 32 reading/lesson combinations
because a missing independent reading can be toggled. Exact routing is
therefore necessary for universal correctness under these observation
limits. Neither archivist receives feedback.

## Why the one-sample test misses the difference

For a map centred on c, the narrow family allows c and its clockwise
neighbor. The wide family allows c and both neighbors. Two neighboring
origins must receive different marks in either family. Two non-neighbors
never require different trays on a shared map. Narrow maps keep them apart.
Wide maps can admit both as outer. This difference matters when a second
sample is present.

| Minimum alphabet for exact routing | Narrow | Wide |
|---|---:|---:|
| One sample | 3 | 3 |
| Two samples, separate three-mark records | 9 | 9 |
| Two samples, one joint mark | **5** | **8** |

These are numbers of distinguishable symbols, not bit lengths. The sender
sees both origins jointly. The two maps can vary independently. The nine
separate-record possibilities are all attainable. There is no adaptive
exchange or shared randomness.

- **One sample.** A mark can cover at most two non-neighboring sites on the
  five-cycle. The sequence 0, 1, 2, 0, 1 suffices. Of 243 three-symbol
  functions, exactly 30 route perfectly in either family. All 30 allow exact
  source recovery on narrow maps. None do on wide maps.
- **Narrow.** In the 5 by 5 origin grid a mark can appear at most once in
  every adjacent two-by-two square, including wraparound. Across two adjacent
  rows it can occupy at most two positions. Summing over the five row pairs
  counts every position twice, so at most five histories share a mark. Five
  marks suffice by assigning (row + 2 times column) modulo five.
- **Wide.** Any pair of origins can coexist in some map. An adjacent first
  coordinate therefore forces distinct marks even if the second coordinates
  are far apart. Each row needs at least three marks. Each mark can occur in
  at most two rows. The 15 required row/mark incidences force at least eight
  marks. Counting only the four histories per mark would give the weaker
  lower bound seven.

A witness for eight marks follows. Row and column indicate the two origins.

| First / second | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 0 | 0 | 1 | 0 | 1 | 2 |
| 1 | 3 | 4 | 3 | 4 | 5 |
| 2 | 0 | 1 | 0 | 1 | 6 |
| 3 | 3 | 4 | 2 | 4 | 2 |
| 4 | 7 | 6 | 5 | 7 | 5 |

## Attacks and failed alternatives

| Correct final labels | Narrow | Wide |
|---|---:|---:|
| Natural | 3,200 / 3,200 | 7,200 / 7,200 |
| Always overwrite with mark 0 | 2,000 / 3,200 | 4,624 / 7,200 |
| Every different replacement | 6,800 / 12,800 | 29,168 / 50,400 |
| Same replacements with hidden clean archive | 12,800 / 12,800 | 50,400 / 50,400 |

- **Hidden archive.** The bypass reads a duplicate of the natural mark.
  Natural behavior cannot locate the causal channel. Restricting swaps to
  other marks possible under the same maps still changes 4,800 of 9,600
  narrow and 17,392 of 41,760 wide answers. The archive changes none.
  Every origin/map row has a valid donor that changes a reservation. Such
  swaps test sensitivity in this model, without excluding additional paths
  in real systems.
- **Missing entries.** The exact decoder can abstain off support. For the
  scored damage controls the preregistered forced fallback selects centre,
  centre for missing entries. A blank means constant mark zero, which can
  itself be a valid mark. Each replacement is counted once per original
  row, rather than once per possible donor history.
- **Broader future.** The frozen five-mark narrow scheme gets 5,200 of
  7,200 under wider support. Even rebuilding the receiver cannot achieve
  perfection with five marks. For example, (0,0) and (1,2) both encode to
  0 but require different actions at centres (1,1). The exact 5,200 is
  specific to the frozen decoder.
- **Lost convention.** A receiver required to tolerate every unknown
  reversible renaming of symbols cannot distinguish two conflicting actions.
  Shared tray semantics and a stable communication convention are built in.
  The participants lack access to the later task, yet already possess
  meaningful procedural knowledge. An arbitrary mark without a convention
  carries no such guarantee.

## Reproduction

[H-6835](../../../hypotheses/H-6835.yaml) · [PRE-6835](../../../prereg/PRE-6835.yaml) ·
[RES-6835](../../../results/RES-6835.yaml). Run from the repository root
with Lean 4.19.0 Std and Python 3.12.

```sh
bash research/parallax/inheritance/check.sh
python -m pytest tests/test_parallax_inheritance.py -q
```

[Handoff](Handoff.lean) proves the general criterion, hidden archive,
observational limits and renaming obstruction. [Ring](Ring.lean) derives
the two-case conflict relation and checks both constructions.
[Bounds](Bounds.lean) proves the capacities and matching minima.
[Axioms](Axioms.lean) reports dependencies for 23 results.

[Python](census.py) groups histories by actual maps. [Lean replay](Replay.lean)
tests pairwise conflicts. Both enumerate all 68,405 nonempty subsets of
25 histories through size five. By size 1 through 5, the numbers that can
share a mark are 25, 200, 600, 575, 10 on narrow maps and 25, 100, 100, 25, 0
on wide maps. A feasible subset could be extended to a scheme by giving
every other history a fresh mark, so the capacity proofs exclude larger
subsets. [Interventions](interventions.py) generates [controls](controls.json).
The executable checks are separate from the proofs and do not certify the
Python implementation. [Counts](counts.json) freezes the census.

**Same-model evidence pending independent reproduction.** Synthetic cases
only. No human or AI behavior measured. CLEAR v1.0 supplied earlier advisory
context in this series. No change to operational authority.
