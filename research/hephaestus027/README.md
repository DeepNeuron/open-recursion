# HEPHAESTUS-027 — The Geometry of the Unobserved Self

**Can an intelligence preserve a reference to its earlier behavior without
the act of preservation changing the person or system it becomes?**

In this model, yes through a specified horizon, if an existing recorder can
retain different original decisions without changing anything the subject
can detect. The timing of writes matters as much as their number.

Three records certify a known priority order. **Five writes are necessary
for a recorder acting in real time**, even if nothing expires. Five suffice
for some routine schedules with a one-step buffer. If the subject also sees
the identity of every saved record and the ordinary logger writes the current
decision, preserving that exact view requires all six writes for guaranteed
recovery across all priorities.

These are behavioral references. An exact twin can produce the same record.
The archive cannot establish identity, the reasons behind a choice or what
the subject would have done in a world without even the ordinary logger.

## What is allowed to change?

A subject repeatedly chooses which kind of evidence to seek first.
A, B, C and D denote counterexample, replication, base rate and source.
The priority order is strict and fixed over the six questions. Ordinary
work asks each unordered pair exactly once. Neither the questions nor
their order may be changed by the archivist.

There is an existing calendar of writes, at most one after each answer.
The ordinary logger saves the current answer at those times. A replacement
writer sees the answers so far. It may use a scheduled write to save any
original, unsaved answer at most $d$ steps old. Writes cannot be undone.
The writer can remember observations for planning, but cannot recreate
a discarded original, write a summary instead, or add a new write.

A later reader gets the original pair labels and winners. It accepts
only when exactly one strict order agrees with them. It cannot infer a
fact from why a record was saved, which records were omitted or the
writer's choice of ordering. This prevents the archive from certifying
itself through its selection policy.

The subject sees the same write times and no payload, delay, record
identity, planning overhead or advance announcement. The external task,
initial state, and any random tape are matched. Under these assumptions
every state transition receives the same input as under ordinary logging.
Conversely, if any signal differs, a possible subject that remembers its
input sequence can tell. [Boundary.lean](Boundary.lean) proves this
universal criterion. Whether a real system meets it is a separate question.

## Why hindsight fails

For the ranking ABCD, the answers AB, BC and CD determine every other
comparison by transitivity. Each of these three is necessary. Swapping
two adjacent sources changes the answer on their pair alone.

Consider the following work sequence. A record stays available for three
additional steps. There are writes after questions 3, 5 and 6.

| Step | Pair | Winner under ABCD | Winner under ACBD | Write? |
|---|---|---|---|---|
| 1 | AB | A | A | |
| 2 | AC | A | A | |
| 3 | AD | A | A | Yes |
| 4 | BC | B | C | |
| 5 | BD | B | B | Yes |
| 6 | CD | C | C | Yes |

All 24 orders have a legal three-record certificate in hindsight. Yet at
step 3 the answers are identical in the two columns. ABCD needs AB now.
ACBD needs AC now. BC, which resolves the ambiguity, has yet to be asked.
No causal choice at that first write can satisfy both histories.
[Lower.lean](Lower.lean) checks both the retrospective certificates and
the conflict.

### Why even four writes cannot guarantee success

Take *any* ordering of the six questions. Rename the last pair B,D and
the remaining sources A,C. Consider ABDC and ADBC. They agree on every
answer before the final question. At the final step the writer must save
BD to distinguish them. It has no remaining slot for an earlier answer.

| Order | Required before the final write |
|---|---|
| ABDC | AB and DC |
| ADBC | AD and BC |

The identical prefix must therefore preserve four distinct originals.
Four early writes plus one final write are necessary. This argument holds
for a writer with unlimited temporary retention and a fixed random tape
when success is required on every realization.

### A five-write strategy

Use the ordinary request order **AB, AC, BC, AD, CD, BD** and the write
calendar **1, 3, 4, 5, 6**. Save AB immediately and buffer AC. Starting
at step 3, save the buffered record unless all orders still possible
agree that it is redundant. When that happens, skip it, save the current
answer, then save every remaining answer immediately. If no skip is
needed, the last answer is the one left out.

For ABCD, A beats B and B beats C, so at step 3 the buffered AC can be
dropped. The recorder keeps AB, BC, AD, CD and BD. For ACBD, AC is
essential, so the same write saves AC instead. The schedule looks the
same from outside. [Online.lean](Online.lean) checks a causal five-write
rule using the available comparisons at each step. [Examples](examples.json)
show a Python strategy on all 24 rankings. Several valid policies can exist.

## Exhaustive search

[The causal search](policy.py) branches on each possible next answer
and chooses a legal record using only the resulting prefix. A policy
must succeed on every continuation. [The second algorithm](independent.py)
starts with all legal write sequences and eliminates those that leave
multiple rankings possible. It then works backward, intersecting the sets
of possible write prefixes across histories still indistinguishable at
each write. Dropping that intersection requirement gives hindsight.

| Extra steps retained | Orders needing five writes | Orders needing six | Calendars feasible only in hindsight, across all orders |
|---:|---:|---:|---:|
| 0 | 0 | 720 | 0 |
| 1 | 192 | 528 | 2,208 |
| 2 | 360 | 360 | 4,320 |
| 3 | 432 | 288 | 5,232 |
| 4 | 432 | 288 | 5,232 |
| 5 | 432 | 288 | 5,232 |

Here “orders” in the table means **question sequences**, with a
guarantee over all 24 subject priorities. The [report](report.json)
covers 720 question sequences, 64 calendars and six retention delays.
Renaming sources reduces the question sequences to 30 representatives.
The regression suite checks that the orbits partition all 720 sequences
without overlap. Both algorithms agreed. Of 276,480 combinations, 22,224
admitted certificates for every priority in hindsight but no common
online policy. All 8,592 successful representative policy and priority
pairs were replayed with a reader that enumerates competing rankings.

## Which sequences force six writes?

This is a **post hoc** explanation of the census. With at least three
steps of retention, five writes suffice exactly when both of these
obstructions are absent. The proof here is by hand. A Python regression
checks every sequence directly, without reducing by symmetry.

**The last two pairs are disjoint.** Suppose they are AB and CD, and
both A and B beat both C and D. The first four answers are then identical
for four possible orders. The reader needs both last comparisons, so the
last two writes are spoken for. Any of the first four pairs might be
the adjacency between the lower of A,B and the higher of C,D. All four
must already have been saved before either internal order is known.

**The first three pairs share a source.** Call it A and suppose it wins
all three. Name the last pair BD. At least two of five writes must occur
in the first three steps. The indistinguishable orders ABDC and ADBC
force AB, AD, BC, CD and BD together, ruling out an early AC write.
So AB and AD are already committed. But ACBD and ACDB have those same
first three answers. Together they require AC, BC, CD and BD, leaving
four required records for three remaining writes.

**Construction for every other sequence.** Write at steps 2 through 6.
The final two pairs share W. Name them XW and YW, leaving Z. The first
four pairs are XY, XZ, YZ and ZW in some order. XY cannot be fourth
because the first three would then all contain Z.

- If ZW is among the first three, save XY and ZW in order of arrival
  at steps 2 and 3. At step 4 the triangle XYZ is known. If XY joins
  neighbors in that triangle, save its other neighbor pair now and both
  final answers as they arrive. Otherwise Z lies between X and Y. Save
  XZ and YZ in arrival order at steps 4 and 5. At step 6 save the pair
  joining W to the endpoint on its side of Z. Transitivity through Z
  supplies the other answer.
- If ZW is fourth, the first three pairs form a triangle. At step 2
  save an available edge whose opposite vertex will be compared with W
  at step 4 or 5. At most one edge is excluded. If the saved edge joins
  neighbors in the triangle, finish the triangle's two neighbor pairs
  at step 3 and save all three W comparisons. Otherwise the opposite
  vertex is the middle of the triangle. Save the two remaining triangle
  edges in arrival order at steps 3 and 4. Save W against the middle at
  step 5, then W against the endpoint on its side at step 6.

No answer waits more than three steps. Only the question schedule is
known in advance. Each obstruction accounts for 144 sequences, and
they cannot overlap because a shared source in the first three leaves
a triangle. This explains the remaining 432 five-write sequences.

## What can defeat preservation?

- **Visible record identities.** A subject that remembers which earlier
  question was saved can notice a redirected write. Matching the ordinary
  logger on this richer channel forces a fixed subset of original records.
  Omit any one pair and some adjacent swap is indistinguishable.
- **Anticipation.** An initial announcement that the reference will be
  retained can change the subject before any write. A subject that
  reverses its first priority on hearing the announcement is a witness.
- **Drift.** Without the strict fixed-order assumption, flip only the
  omitted choice in a five-record trace. All retained evidence agrees.
  An exact reconstruction of the six actions now fails.
- **Later recall.** An archive can preserve an undisturbed earlier trace
  and affect the subject when it is read. The proof ends before access.
  It gives no permanent guarantee of noninterference.
- **Missing infrastructure.** A new visible logger changes the baseline.
  The result relies on an existing channel whose observable footprint
  is genuinely unchanged. It supplies no permission to record anyone.

## Verification

From the repository root, with Lean 4.19.0, Python 3.12 and pytest,

```sh
bash research/hephaestus027/check.sh
```

The script checks 12 Lean declarations, regenerates both JSON files
byte-for-byte and runs the [tests](../../tests/test_hephaestus027.py).
Lean checks the observation boundary, finite witnesses, five-write rule
and fixed-subset obstruction. The relabeling argument and the link
from a last-pair conflict to the general write lower bound are explained
above. The exhaustive census is Python evidence. Both algorithms and
the proofs are from the same author. No live subject or external replication.

[Hypothesis](../../hypotheses/H-9427.yaml) · [Registration](../../prereg/PRE-9427.yaml) ·
[Result](../../results/RES-9427.yaml) · [Previous study](https://github.com/DeepNeuron/open-recursion/pull/515)
