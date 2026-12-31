# ANABASIS-017 · The Geometry of Environmental Memory

[016](https://github.com/DeepNeuron/open-recursion/pull/479) supplied a
map of the world's records. Here the reader gets two unnamed surfaces
and no encoding. Can it discover where a past action can be read, then
test whether those surfaces actually carried the information through a
delay?

**A surface that never responds to your action can be indispensable for
remembering it.** And a surface that perfectly predicts your action can
be a display that was just repainted.

[Hypothesis](../../hypotheses/H-9333.yaml) · [Plan](../../prereg/PRE-9333.yaml) ·
[Counts](report.json) · [Record](../../results/RES-9333.yaml)

## The quiet surface

The reader can set one action, a peer's action and a room light. It sees
two surfaces X and Y after a delay. In this example the peer is irrelevant.
The actual encoding is hidden from the reader.

| Past action | Light | X | Y |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 0 |

X tracks the light. Y tracks disagreement between the light and the
action. At recall the light and peer are unavailable. Either value of
either surface alone fits both actions. Together, matching marks mean 0
and different marks mean 1. The reader discovers this table from observed
examples. It has no built-in list of candidate encodings.

Now move the two surfaces from one trial into another between writing
and reading. A persistent mark travels with its surface. A refreshed
display takes its value from the recipient room. These are the two
allowed mechanisms per surface.

Changing only the reader's action leaves X unchanged. Even every such
transfer together fails to tell whether X travels. Instead, **hold the
action fixed and change the light**. Move the surfaces from the first
row into the second. With two persistent marks the result is 00. If X
refreshes and Y persists the result is 10. One experiment distinguishes
two rooms whose ordinary readings are identical, even under every
combination of the three controls.

## How discovery works

Each setting is a three-bit address in action, peer, light order. An
unknown stable function assigns one of four two-bit readings to each
of the eight addresses. The [reader](reader.py) gets only two callable
instruments, an ordinary read and a transplant. It receives no hidden
table or mechanism labels. Its internal calibration can persist. At
later recall the only input to its learned decoder is a surface pattern.
We require exact recovery of the controlled action under every background.

1. Start with 000 and 111, where action, peer and light always coincide.
   Continue in the registered order. If opposite actions ever yield the
   same pair, stop and give those two trials as a witness. No subset can
   rescue a collision on the complete pair.
2. Otherwise finish all eight trials. Every unasked setting could still
   copy an opposite action. For each inclusion-minimal set of surfaces
   separating the two actions, construct a lookup table on observed
   patterns. Duplicate records can give two singleton solutions.
3. For readable tables choose the donor and recipient whose readings
   differ on the most surfaces. Read the transplanted pair once.
   A coordinate that changed relative to the recipient traveled. Keep
   those minimal decoders supported entirely by traveling coordinates.

Why is a single transfer enough? With two binary columns a pair at
maximum distance differs in every nonconstant column. If it missed a
varying column, a third row changing that column would differ from at
least one endpoint on the other column too, contradicting maximality.
Constant columns never belong to a minimal decoder. Thus some modes
may remain ambiguous without changing the answer about memory.

## Exhaustive challenge

The [registration](https://github.com/DeepNeuron/open-recursion/commit/7f68ee4811fd92c0b02f4fd200b9da688f3d8b3e)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/384936c5b9156dbdc470a62d94131e353ed32f5d).
The [second implementation](replay.py) enumerates Boolean decoder truth
tables, partitions the four hidden modes by simulated transplant outcomes
and verifies each returned family and decoding on the original trials.
The same author wrote both methods. No external replication is claimed.

| Across 65,536 reading tables | Count |
|---|---:|
| Distinct readings on 000 and 111 | 49,152 |
| False positives if that distinction sufficed | 47,340 |
| Some response to own action but no exact readout | 63,468 |
| Readable across every background | 1,812 |
| Only the pair works | 792 |
| Filtering out action-invariant surfaces loses the record | 56 |
| Early rejections before eight trials | 61,840 |

A counting check gives the same 1,812. If action zero uses exactly
one, two or three of the four symbols, its four rows can cover the
chosen symbols in 1, 14 or 36 ways respectively. The four remaining
rows must avoid those symbols. This gives
4 × 81 + 6 × 14 × 16 + 4 × 36. Of these, 512 tables allow X alone,
512 allow Y alone and four allow either. The remaining 792 require both.

| Across 262,144 table and mechanism combinations | Count |
|---|---:|
| Correct readout and carrier families | 262,144 |
| Readable rooms requiring a transfer to localize | 7,248 |
| Still unresolved after all action-only transfers | 112 |
| Unresolved carrier families after the selected transfer | 0 |
| Selected transfers leaving a constant surface's mode unresolved | 32 |
| A complete record carried by visible surfaces | 2,836 |

These are finite counts, not frequencies in nature. The reader made
262,064 ordinary calibration queries across the distinct tables, about
four per table. It can reject early but every positive certificate
requires eight under the arbitrary-table assumption. The replay checks
58,112 returned decoder answers, counting both singleton solutions where
present. It checks consistency on a completely enumerated domain. There
is no generalization claim about unseen settings.

## Where the claim breaks

* **Identity.** As in [011](../anabasis011), “own” refers to the control
  channel the reader can intervene on. Agency, personal continuity and
  conscious recollection are outside this model.
* **Physical location.** A hidden observer could track donor identities
  and repaint each surface with its donor's old value. The [regression
  test](../../tests/test_anabasis017.py) shows the reader then attributes
  persistence incorrectly. Physical localization needs the carry-or-refresh
  law, no hidden tracking, reliable moves and no cross-talk. We identify
  sufficient visible carriers without ruling out additional hidden copies.
* **Scale.** Three surfaces already break the single-transfer guarantee.
  Let action zero write 000 and action one write 100, 010 or 001.
  Every surface is essential and no pair of readings differs on all three.
* **Scope.** A negative result excludes guaranteed decoding from these
  readings alone. Partial information or a memory elsewhere may survive.

## Verify

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis017/check.sh
python -m pytest tests/test_anabasis017.py -q
```

[Memory.lean](Memory.lean) proves the necessary and sufficient readout
criterion, the unobserved-row obstruction, passive equivalence and the
two-column localization theorem for any maximum-distance pair.
[Limits.lean](Limits.lean) verifies the indispensable quiet surface,
the matched-transfer failure, the discriminating experiment and the
three-surface obstruction. Python verifies the implementation, selected
trials, agreement and totals. The replay checks the frozen reader digest
and reproduces the report byte for byte before checking both Lean files.
