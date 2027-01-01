# ANABASIS-024 · The Geometry of Actuality

Can an intelligence discover that a transition actually occurred rather
than merely infer a consistent history?

**A snapshot can certify a particular event even when it cannot recover
the starting state or the relative order of two events it certifies.**
The certificate depends on knowing which states could have been prepared
and how the system could change. These laws are supplied to the reader.

[023](https://github.com/DeepNeuron/open-recursion/pull/493) left three
objects on a table. A relation could force a middle even if nothing moved.
Here the reader has to rule out the static display and *every* history
that avoids the claimed event. It receives no clock, event log, preferred
history or probability law.

[Hypothesis](../../hypotheses/H-9340.yaml) · [Preregistration](../../prereg/PRE-9340.yaml) ·
[Report](report.json) · [Result](../../results/RES-9340.yaml)

## The bin that hides its own arrival

Eight identical tokens are divided among A, B, C and D. Each bin started
with at most three. The only possible steps move one token from a nonempty
source along A → B, B → C, C → D or D → C. Each lane can be used once.
Storage is unrestricted after preparation. Doing nothing is allowed.

| Bin | A | B | C | D |
|---|---:|---:|---:|---:|
| Final count | 0 | 1 | 3 | 4 |

D needed an arrival, so C → D occurred. C itself looks ordinary. But C and
D together hold **seven** tokens and could have started with at most **six**.
B → C was the only way into that pair. It happened too.

| Possible start | Chronological transfers |
|---|---|
| (0, 2, 3, 3) | B → C, C → D |
| (0, 2, 3, 3) | C → D, B → C |
| (1, 1, 3, 3) | A → B, B → C, C → D |

All three reach the same snapshot. Both certified transfers occurred in
each, even though either can come first. Nothing identifies a particular
token as having travelled from B to D.

Change **one assumption** while keeping the snapshot fixed.

| Change | What remains justified |
|---|---|
| Delete B → C | The pair cannot reach seven. Reject the evidence and model together. |
| Allow a hidden A → D | Some movement remains certain. A → D alone from (1, 1, 3, 3) avoids both previously certified events. No lane is common to all histories. |
| Raise the starting cap to four | The displayed state could be the start. C → D followed by D → C also fits, even with that exact start. |

## What Lean checks

For a finite site set, give each site a nonnegative integer initial upper
bound and a nonnegative integer final count. A cut is any subset S. Define

```text
slack(S) = initial capacity in S + number of lanes entering S − final count in S
```

An entering lane comes from outside S. A tight cut has zero slack.
[Actuality.lean](Actuality.lean) defines an ordered legal trace with
nonnegative inventories, source availability and consumption of each lane.
[Flow.lean](Flow.lean) proves the cut lemmas. The statements apply beyond
four sites and allow unequal bounds.

* **Runs.conserves** proves equality of the initial and final totals. The
  final counts therefore fix the required total at preparation.
* **feasible_iff** proves a legal history exists exactly when every cut has
  nonnegative slack. This check comes first to avoid vacuous attribution.
* **movement_iff** shows some transfer is necessary exactly when a final
  count exceeds its initial bound, given feasibility. Otherwise the empty
  run is a witness.
* **forced_iff** proves that in a feasible network with distinct directed
  lanes, an allowed lane occurs in all legal histories exactly when it
  enters a tight cut.
* **actual** applies the certificate directly to a specified real run,
  conditional on that run satisfying the model.
* **noDecoder** and **roundTrip** expose the limit. If the endpoint can be
  prepared and a nonempty run also reaches it, any observation computed
  from the endpoint alone is identical in the two cases. The two-bin
  witness even preserves the initial state.

### Why the converse works

Suppose all cuts pass and a site d exceeds its initial bound. Take the
union of every tight cut excluding d. This union is tight because cut
slack is submodular and nonnegative. Some lane into d must come from
outside that union. Otherwise adding d would increase no incoming capacity
and make slack negative. Undo one such transfer and remove its lane.
Only cuts that the lane leaves lose slack. Each had at least one unit to
spare by the choice of source. This gives a smaller feasible instance.
Repeat until the remaining inventory can be prepared directly.

Now delete a candidate lane without changing the counts. Only cuts it
enters lose a unit. If none was tight, the smaller graph still passes,
so the construction gives an avoiding history. If one was tight, deletion
is impossible. This is a unit-capacity flow argument with an explicit
legal ordering of transfers. The proof uses classical reasoning for
existence. The Python reader computes certificates separately.

## Exhaustive comparison

For each initial cap the census covers 4,096 directed graphs on four
labelled sites and 165 possible final inventories totalling eight. Each
evidence cell counts once. These counts are **not** probabilities of
events. The frozen [reader](reader.py) and [forward replay](replay.py)
agreed on all **2,027,520** cells.

| Cells unless marked | Cap 2 | Cap 3 | Cap 8 |
|---|---:|---:|---:|
| Feasible | 141,312 | 402,432 | 675,840 |
| Rejected | 534,528 | 273,408 | 0 |
| Movement required | 137,216 | 275,456 | 0 |
| Movement required, no common lane | 26,112 | 115,712 | 0 |
| At least one forced lane | 111,104 | 159,744 | 0 |
| Forced lane, multiple starts and ordered histories | 0 | 141,792 | 0 |
| Forced lane, one start and multiple orders | 107,072 | 12,288 | 0 |
| Both static and moving histories | 3,553 | 125,439 | 670,397 |
| Mandatory lane instances | 282,624 | 265,728 | 0 |
| Of those, requiring a group of two or more | 135,168 | 30,720 | 0 |

At cap two the start is fixed. At three the start is partially known.
At eight every final state is an allowed preparation. The multiple-start
row counts distinct sequences, which can also differ in their lane sets.
The worked example separately establishes ambiguity of relative order.

Replay starts at every admissible preparation and extends sequences by
unused lanes from occupied bins. It stores possible starts and a sequence
count saturated at two for each exact used set and endpoint. A subset
transform then combines these disjoint families for each allowed graph,
intersecting the used sets. The singleton comparison checks each mandatory
lane against its destination's maximum individual stock. Both methods
share the lane indexing and author. Lean checks the mathematical claims.
Python checks the finite counts. This is an internal comparison.

## Reproduce

From the repository root with Python 3.12 and Lean 4.19.0 (Init only),

```sh
bash research/anabasis024/check.sh
python -m pytest tests/test_anabasis024.py -q
```

The script checks the reader digest, regenerates the JSON byte for byte,
compiles the proofs with warnings treated as errors and prints the axiom
dependencies. The report includes an explicit zero for rejected cells
at cap eight after a regression test caught a missing zero-valued key.

## The remaining empirical question

Which independent measurement established the preparation bound and
excluded unrecorded entrances? A reader given only the final counts cannot
verify those premises by reusing the very excess they explain. The study
assumes an episode, accurate counts and complete transfer rules. It
neither learns those rules nor derives the existence of time from a static
relation. An uncertified lane may be optional or impossible.
