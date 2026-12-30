# ANABASIS-005 · The Geometry of Conceptual Invention

**Which fact about the past is worth remembering?** In this experiment it is
the answer to a question about the future. *If I sent C now, would the
instrument move?* Two evidence panels together determine how to update that
answer without ever sending the probe or reading the hidden value.

Take two histories, BC and CB. Append a million copies of A to each. Both
histories contain exactly the same counts of every command. The last million
command/response pairs are identical. In the inferred model the next C
returns **0** in the first history and **1** in the second. Lean proves this
for every finite lag. The largest lag measured on the device was 256.

## What the learners got

The instrument [meter.c](meter.c) resets at a power of two. A, B and C add
one, three and two quarters of the local floating-point spacing, respectively.
Each operation rounds before the next. The author designed the challenge
knowing the arithmetic. [infer.py](infer.py) receives only words over ABC
and a move bit per command. It sees no exponent, offset, accumulator,
parity feature or previous ANABASIS table.

We supplied the alphabet, deterministic transitions, reset state 0 and a
budget of one or two states. The invention is relative to that language.
The learner has to construct the distinction between histories, its
observable meaning and the update law. This is a rediscovery of known
arithmetic in a designed setting.

| Binary64 seed evidence at 1 | One-state fits | Two-state fits | Disagreement among fits |
|---|---:|---:|---|
| Left, nine length-two words | 0 | 8 | BAC gives 100 or 101 |
| Right, B before those nine words | 0 | 4 | AC gives 00 or 01 |
| Both | 0 | 1 | None within budget |

One method enumerates all 8 and 4,096 complete tables and intersects
the private solution sets. A single solver given the pooled data gets
the same result. A second method groups histories by their available
one-step replies to A, B and C. It constructs transitions from observed
successors. In general immediate agreement need not persist. Here the
unique table and the proof about every continuation justify this grouping.

| Inferred state | Replies to A, B, C | Successor after A, B, C |
|---|---|---|
| 0 | 0, 1, 0 | 0, 1, 0 |
| 1 | 0, 1, 1 | 1, 0, 0 |

Thus A preserves the bit, B flips it, and C reads and clears it. Two
histories have the same state exactly when **every** continuation
produces the same future outputs. C alone witnesses inequality. This
partitions histories into two classes. We assume no metric on minds.

## Frozen forecast and measurements

[Preregistration](https://github.com/DeepNeuron/open-recursion/commit/13cfb00526daf00832026e4fc529a98307d3a959)
preceded seed collection. The
[forecast commit](https://github.com/DeepNeuron/open-recursion/commit/4303d19bd9697bc7cee038a885d321e193be6a1b)
preceded holdout collection. One forecast was used unchanged at all six
settings. Each setting has 243 length-five words plus eight pairs of
delayed probes. The settings cross binary32 and binary64 with initial
values 2^e for e in {−60, 0, 60}. These are repeated tests of one
mechanism, with substantial prefix overlap.

| Method | Wrong words per 259 | Wrong bits per 2,285 |
|---|---:|---:|
| Frozen state model | 0 | 0 |
| Seed majority per command, ties to zero | 115 | 124 |
| Integer nearest reference | 0 | 0 |
| Richer observer counting all preceding moves | 0 | 0 |

Every setting had the same scores and eight collisions. Totals are
1,554 words and 13,710 bits, with 744 bit errors for the stateless
baseline. All 18 seed traces agreed with the integer reference. The
richer observer uses measured past outputs. The frozen predictor needs
only the command sequence from reset. Neither implementation establishes
that two agents are necessary. The separation concerns access to evidence.

**How the conclusion can fail.** Grant the observer cumulative output
counts and parity is available directly. Enlarge the machine budget and
a counter can invert the 260th response, fitting all measurements while
disagreeing on a longer word. Change the grid spacing and the interpretation
may break. No measured word can reach the next binade since it advances at
most 259 steps, far fewer than 2^23. These results give no general
identification guarantee for physics, agents or arbitrary programs.

## Proof boundary

[State.lean](State.lean) uses Lean 4.19.0 and Std. The check script also
generates a Lean theorem from [seed.json](seed.json), checks all 18 traces
and compares the six learned cells against [forecast.json](forecast.json).

- `fromSeed` and `identified` force the complete Boolean machine with reset fixed.
- `futures` and `minimal` certify sufficiency and two distinguishable reachable states.
- `twins` and `noWindow` exclude any fixed suffix length even with all input counts.
- `grid`, `update` and `refinement` connect traces of every length to
  nearest rounding on an ideal uniform grid with ties to even. The grid
  index starts even for our resets. Hardware, the C compiler and Python
  collection are outside the proof.

## Replay

From the repository root, with Python 3.12 and Lean on PATH, run

```sh
bash research/anabasis005/check.sh
python -m pytest tests/test_anabasis005.py -q
```

The audit rebuilds the forecast, verifies its digest, decodes each string
in [observed.json](observed.json) using the word lengths in
[experiment.py](experiment.py) in order, and compares [report.json](report.json)
byte for byte. Tests include relabeling, malformed records, a corrupted
measurement and the delayed alternative.

For a separate native run use GCC with C11 support on a binary32/64
machine in round-to-nearest mode. Supply an unused absolute path.

```sh
bash research/anabasis005/replicate.sh "$PWD/replication-005"
```

The script keeps fresh raw logs there. A repeat on the original host
agreed byte for byte. All constructions and checks here share authorship.
Independent external replication remains open.

### Which theorem already travels?

In the same two-state grammar each panel separately proves that **B
changes the reset state**. The left compares C with BC. The right
compares BC with BBC. Those replies are visible in the respective
traces, even when a word appears only as a prefix. Neither panel
separately fixes the full update law.

The supplementary [LeanDuet projection](projection.json) checks two
definitionally identical statements. The proof bodies use the left
hypothesis in slot 2 and the right hypothesis in slot 3 respectively.
Both rely on the same intermediate fact that C after B moves. Disjoint
word lists and different proof dependencies still permit shared evidence.

To rerun this optional test, pass the absolute path of a clean trusted
[LeanDuet checkout](https://github.com/DeepNeuron/leanduet/tree/57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c)
at that revision to `check.sh`. This runs its Python and Lean code and
requires Lake.
