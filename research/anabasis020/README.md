# ANABASIS-020 · The Geometry of the Unobserved Future

Can an intelligence distinguish the effects of self-observation from
its own natural evolution?

[019](https://github.com/DeepNeuron/open-recursion/pull/485) could recover a
past search order from old work counts. Its counterexample was natural
drift. Here the search order may evolve even if nobody watches. We track
one feature of each successive search, the **first memory location read**.

**An effect can be certain even when no individual moment is certain
to have changed.** The conclusion depends on what counts as a state.

[Hypothesis](../../hypotheses/H-9336.yaml) · [Design](../../prereg/PRE-9336.yaml) ·
[Report](report.json) · [Result](../../results/RES-9336.yaml)

## A contradiction across time

Start at I. The first attempt to observe occurs just before step 1.
There are no historical records in this example.

| History | Start | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Monitored | I | J | I | X | X |
| Possible natural history A | I | J | I | J | I |
| Possible natural history B | I | X | X | X | X |

A agrees at steps 1 and 2. B agrees at steps 3 and 4. Every column has
a natural explanation. But a single fixed deterministic rule would have
to send I to J on its first visit and to X on its second. So under this
model *somewhere* the monitored execution departed from its natural path.

The example also exposes the assumption. If the second visit to I has a
different hidden clock value, the two I states can have different natural
successors. A [regression test](../../tests/test_anabasis020.py) reproduces
the monitored row exactly with such a clock and no observation effect.
In a real memory system the first location alone may be far from a complete
state. The experiment supplies state sufficiency and excludes other changes
between branches. It cannot establish either condition from this sequence.

## What the reader knows

Use I and J for internal locations and X and Y for external ones as in 019.
Natural evolution follows an unknown fixed function f on the four states.
A pre-existing, nonreactive archive R gives some genuine edges of f.
The start x, R and the monitored word are public. Neither f nor the
unobserved trajectory is supplied. The effect at step t means the observed
site differs from the site reached by t natural steps from x. It measures a
difference in state, not the duration or mechanism of the intervention.

* **Unrestricted observation** allows any monitored word. To test a
  proposed natural word, add its transitions, including the edge from x,
  to R. The word is possible exactly when every source has at most one
  destination. The remaining edges can always be filled in. Applying this
  test to the monitored word determines whether zero effect is possible.
* **A one-step intervention**, called a pulse here, allows an arbitrary
  first destination. All later steps use f. Add only the monitored
  transitions *after* step 1 to R before the same test. A conflict rejects
  the pulse assumption. An empty answer set never licenses a verdict.

The [reader](reader.py) branches only on missing successors and remembers
each choice on revisits. It returns all natural words and all corresponding
disagreement masks, with the first step in the low bit. In the table above,
a pulse supplies J → I, I → X and X → X. This forces B. The two histories
meet again at step 3. A final snapshot alone would miss the effect.

## What a wrong pulse assumption can hide

Suppose the monitored history is I → J → I → J → I. With no archive, a
pulse forces the natural rule I → J and J → I and hence an identical
natural history. But the original rule could have kept I fixed forever
and inspection could have installed the alternating rule permanently.
The pulse reader would then give a confident, wrong no-effect verdict.

The reverse error is impossible here. An unchanged path already obeys
the true natural rule on every step, so the same rule survives the pulse
restriction. A feasible pulse model cannot manufacture certainty of an
effect. It can still get the timing or the whole trajectory wrong. This
one-sided guarantee assumes true records and a sufficient stationary state.
It concerns a binary verdict over the whole window.

## Exhaustive replay

[Registration](https://github.com/DeepNeuron/open-recursion/commit/0ba61d87cc3c6f854f7d27c03f9d7c9abfbf9157)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/fccb9afb57ed7ec7e191d6ccf1cf82170dd10f0f).
Four starts × 256 natural maps × 16 archive subsets × 256 monitored words
give 4,194,304 cases. Of those, 65,536 obey the true natural map on the last
three steps. This observational criterion includes coincidental agreement.
No probability model or population prevalence is inferred.

| Quantity determined by the evidence | Unrestricted, all cases | Pulse, valid cases only |
|---|---:|---:|
| Denominator | 4,194,304 | 65,536 |
| Entire natural trajectory | 1,089,536 | 45,376 |
| Entire disagreement mask | 1,089,536 | 45,376 |
| Whether any effect occurred | 4,017,920 | 50,176 |
| First divergence, including never | 1,887,872 | 50,176 |
| Whether the final states agree | 1,459,200 | 45,376 |
| Effect certain, no single step certainly different | 1,718,400 | 0 |
| Effect and eventual endpoint agreement both certain | 269,088 | 15,696 |

All 1,089,536 exact unrestricted paths were gains over the empty archive.
On the same 65,536 valid cases, pulse transport raised exact path recovery
from 17,024 to 45,376. On the full unrestricted panel, 1,032,192 actual
paths diverged and ended together. Only 269,088 of these reunions were
forced by the evidence. Counts by archive size are in [report.json](report.json).

Among 4,128,768 cases that violate transport, 3,615,744 were rejected.
Of the remaining 513,024, the pulse reader gave 386,304 unique paths,
334,104 of them wrong. It gave 426,624 definite effect verdicts and
missed 66,336 effects. Rejection and ambiguity count separately.

## Verification

Run from the repository root with Python 3.12 and Lean 4.19.0 Std.

```sh
bash research/anabasis020/check.sh
python -m pytest tests/test_anabasis020.py -q
```

[Evolution.lean](Evolution.lean) proves the consistency criteria for
arbitrary states and finite horizons, the pulse verdict asymmetry and
the exact archive coverage criterion. On at least two states, a realized
path is uniquely determined precisely when all its used transitions are
recorded. [Witnesses.lean](Witnesses.lean) proves the joint contradiction,
reunion and missed effect examples. [Python](replay.py) checks the frozen
reader digest, enumerates whole maps and compares both sets in all 640,000
distinct evidence cells, weighting each by its number of underlying maps.
The check script compares the serialized report byte for byte. Both
implementations have the same author. Independent reproduction remains open.
