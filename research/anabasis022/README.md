# ANABASIS-022 · The Geometry of Endogenous Time

Can a system recover a temporal coordinate from its own unordered records?
[021](https://github.com/DeepNeuron/open-recursion/pull/489) supplied two clocks.
Here the reader receives six five-bit snapshots as a **set**. No clock,
timestamp, episode age, start, endpoint or preferred ordering accompanies it.

The answer splits in three. A system can sometimes recover **separation**
in steps. To choose a **direction**, it needs an asymmetry such as a
physical law about how memories form. Neither result calibrates **duration**.

[Hypothesis](../../hypotheses/H-9338.yaml) · [Plan](../../prereg/PRE-9338.yaml) ·
[Report](report.json) · [Result](../../results/RES-9338.yaml)

## A case you can check by hand

Take the unordered set
`{00000, 00001, 00011, 01101, 10101, 10111}`.
Call the switches A through E from left to right. All five change.
Try removing each column in turn. Require distinct remaining states and
one switch change at every step along a path visiting all six. Only
removing A allows a path, and it allows both directions along the same line.

| Inferred rank | Snapshot | Four remaining switches | D | A |
|---:|---|---|---:|---:|
| 0 | 00000 | 0000 | 0 | 0 |
| 1 | 00001 | 0001 | 0 | 0 |
| 2 | 00011 | 0011 | 1 | 0 |
| 3 | 10111 | 0111 | 1 | 1 |
| 4 | 10101 | 0101 | 0 | 1 |
| 5 | 01101 | 1101 | 0 | 0 |

A from ranks 1 through 5 reads **0 0 1 1 0**. D from ranks 0 through
4 reads exactly that sequence. Under the recording hypothesis, A copies
the preceding D. The first A is unconstrained. In reverse, no choice of
column, source or polarity fits either permitted copying mode.

[Witness.lean](Witness.lean) checks both enumerations by kernel reduction
on the concrete archive. The code numbers bits from the right starting at
zero, so A is bit 4 and D is bit 1. A test also feeds all 720 input
permutations to the Python reader.

## What the system is told

The [reader](reader.py) searches three model classes over the same set.

1. **Locality alone.** One unknown register may behave arbitrarily. The
   other four switches describe a complete simple path through a cube.
   Consecutive states differ in one core bit. No state repeats.
2. **Recording.** The register copies one fixed core bit, possibly inverted,
   either at the same visit or one step later. The mode, source, polarity
   and register are all unknown. Every surviving path and law is retained.
3. **Symmetric control.** Also admit time-reversed delayed copying, with
   the last register value free. This restores the mirror of every solution.

For each candidate path the reader assigns integer ranks starting at zero.
It compares the 15 distances between named snapshots. All distances are
known exactly when every candidate gives the same distance vector. The
order is known when exactly one directed path survives. An empty answer
rejects the model. Sorting words only indexes the pairs and archives.

A bare set is compatible with every permutation. The experiment supplies
the hypothesis of a complete sequence, the unit of change and a restricted
family of recording mechanisms. What is constructed from the data is a
coordinate on the snapshots. It does not invent the concept of succession
from nothing. Counting transitions also says nothing about seconds elapsed.

## Which information survives reversal?

[Geometry.lean](Geometry.lean) proves that equal distances on a bounded
line spanning both endpoints leave at most reflection. If a valid history
and its reverse have identical evidence, no decoder can always choose
correctly. Adding reversals preserves the possible distances of each pair.
Rescaling by any positive integer preserves every strict ordering.

There is a sharper obstruction for a fixed source and polarity. Write s
for the source after polarity and r for the register. Suppose
r(i+1) = s(i) from step 0 through step n−1. The same law works backwards
exactly when r(0) = s(1) and s(i) = s(i+2) wherever defined, for n ≥ 1.
The proof includes the free endpoint. Even if that test rules out reversal
for this particular law, another source or register could explain it.
The search therefore keeps every candidate.

The [reverse-preparation test](../../tests/test_anabasis022.py) makes
the example above run backwards with the register anticipating the next
value. The recording reader confidently picks the wrong direction.
The symmetric reader preserves both. The snapshots cannot establish
which physical preparation was used.

## Exhaustive replay

[Registration](https://github.com/DeepNeuron/open-recursion/commit/cae91862671e0f761113b0a9cc949cc59ba92099)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/44115569264c272a8608b27e55ad065226050444).
The [forward generator](replay.py) enumerates starts and five flip choices,
rejects repeated core states, inserts the register in all five positions
and simulates every copy law. It also tries all 64 arbitrary register
columns for the locality control. It groups results by the set given to
the reader. The common evaluation support consists of all archives
generated by the recording model.

| Evidence model | Exact distances, archives | Exact order, archives | Exact distances, worlds | Exact order, worlds |
|---|---:|---:|---:|---:|
| Denominator | 134,400 | 134,400 | 506,880 | 506,880 |
| Locality alone | 71,040 | 0 | 168,960 | 0 |
| Recording | 88,320 | 46,080 | 195,840 | 46,080 |
| Symmetric control | 88,320 | 0 | 195,840 | 0 |

Each archive counts once in the first two columns. The last two count
every generating path, register, source, polarity, mode and permitted
initial value. Many worlds can yield one set. Neither weighting estimates
how often real agents recover a history.

- Recording resolved 17,280 additional geometries. In 42,240 archives
  every distance was known but the arrow remained ambiguous.
- 112,640 archives excluded every instantaneous law. Inferring lag alone
  therefore did not in general settle direction.
- 101,760 archives fixed the register and 51,840 fixed the whole law.
  No archive fixed a directed order while leaving the law ambiguous in
  this panel. This last count is a finite result, not a general theorem.

[report.json](report.json) includes ambiguity histograms, example sets
and the additional counts under both weightings.

## Reproduce

From the repository root with Python 3.12 and Lean 4.19.0, run

```sh
bash research/anabasis022/check.sh
python -m pytest tests/test_anabasis022.py -q
```

The script checks the frozen digest, reconstructs the report byte for
byte, and checks both Lean files. Python verifies the finite census.
Lean verifies the general mathematical claims and the six-event example.
Both methods have the same author. Independent reproduction remains open.
No code dependency on 021.
