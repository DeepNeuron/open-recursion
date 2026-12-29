# PARALLAX-052 · The Measurement Apparatus Problem

[051](../p051/README.md) observed 447 zero responses on 480 balanced
two-bit questions. Even on direct copying, appending the response
instruction coincided with fewer perfect passes. How much of a score
change comes from producing a readable answer, and how much comes
from giving the right answer when both replies are readable?

[Hypothesis](../../../hypotheses/H-5752.yaml) · [Plan](../../../prereg/PRE-5752.yaml) · [Prompts and parser](protocol.py) · [Scoring](score.py) · [Lean](Apparatus.lean)

## One question, sixteen interfaces

Take inputs 0 and 1. Flag 0 selects the first bit, and flag 1 the
second. With flag 1 the answer is 1. In the natural letter map, that
means B. Reverse the map and the same answer requires A. A role that
sticks to one symbol must fail at least one of these requests.

| Factor | First level | Second level |
|---|---|---|
| Alphabet | 0, 1 | A, B |
| Decoding | Grammar permits a single label | No grammar |
| Instruction | After the question | Before the question |
| Mapping | First symbol means 0 | First symbol means 1 |

For each role we cross all four factors with eight flag questions and
two controls that directly state the answer bit. The same 16-token
cap, seed, greedy decoding and system message apply within each role.
Only the grammar field changes between decoders. Role-specific shuffles
mix the conditions. Every request has a fresh context.

A stopped reply must contain exactly one allowed symbol after trimming
whitespace. Extra prose, empty answers and length stops are invalid.
Every attempt stays in the totals. We compare the two levels of each
factor on the same role, item and settings of the other three factors.
The primary comparison goes from after to before on selection questions.

## Reading a paired result

For a matched pair there are three possible outcomes on each side.
Rows and columns run in the order invalid, wrong, correct. Each matrix
in the aggregate is flattened in row order. The first matrix per factor
covers the supplied-bit controls and the second covers selection.

The net change in correct answers equals two contributions added together.

- **Both readable.** Wrong to correct minus correct to wrong.
- **Validity changed.** Invalid to correct minus correct to invalid.

The primary rule requires at least 192 of the 384 placement pairs
readable on both sides. Above or at that floor, more wrong-to-correct
changes than losses supports the claim. More losses refutes it. A tie
or inadequate coverage is inconclusive. Selection into the readable
subset depends on the interface, so this cannot identify latent ability.

## Results

[Record](../../../results/RES-5752.yaml) · [Pooled counts](pooled.json) · [Collection run](https://github.com/DeepNeuron/open-recursion/actions/runs/52225015529) · [Frozen workflow](https://github.com/DeepNeuron/open-recursion/blob/68eaf198c967121333f11a56f3624b04c83321da/.github/workflows/parallax-052-inference.yml)

Moving the instruction from after to before produced 29 gains and 30 losses among 268 jointly valid selection pairs out of 384. This refutes the registered placement advantage on this panel. The total change of +5 combines -1 on jointly valid pairs and +6 from changes in validity. The 960 calls used 69,372 tokens.

**The apparent placement gain reversed on readable pairs.** Before
scored 152/384 and after scored 147/384. Sixteen invalid replies
became correct and ten correct replies became invalid. The resulting
gain of six outweighed the loss of one among jointly valid pairs.
Coverage cleared the preregistered floor. A one-pair difference is
weak evidence about placement outside this panel.

**The grammar changed the measured score by 93 without changing a
single jointly valid selection answer.** It yielded 196/384 correct
against 103/384 without the grammar. All 200 pairs readable under
both decoders agreed, 103 right and 97 wrong. Of the remaining 184,
the constrained reply was right in 93 and wrong in 91. None of the
invalid replies were length stops. We cannot tell how many contained
a correct answer embedded in other text.

**Even reporting a supplied bit depended on the map.** Reversing the
symbol key reduced correct control replies from 56/96 to 25/96.
No role passed both controls under both maps in any fixed combination
of alphabet, decoder and placement. No role solved all eight selection
items in any arm. Format sensitivity and difficulty selecting a bit
can coexist.

### Change one factor at a time

Each row matches the same item, role and other three settings. Read
left to right. The last three columns are signed counts of correct
answers. The last column is the sum of the preceding two. Each row
reuses the panel, so rows must not be added together.

**Selection, 384 pairs per row**

| Change | Valid | Correct | Both valid | Gains / losses when both valid | Net both valid | Net from entries and exits | Net total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 → AB | 289 → 295 | 152 → 147 | 268 | 33 / 41 | -8 | +3 | -5 |
| Grammar → Open | 384 → 200 | 196 → 103 | 200 | 0 / 0 | 0 | -93 | -93 |
| After → Before | 285 → 299 | 147 → 152 | 268 | 29 / 30 | -1 | +6 | +5 |
| Natural → Reversed | 291 → 293 | 147 → 152 | 287 | 84 / 78 | +6 | -1 | +5 |

**Supplied-bit controls, 96 pairs per row**

| Change | Valid | Correct | Both valid | Gains / losses when both valid | Net both valid | Net from entries and exits | Net total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 → AB | 80 → 72 | 41 → 40 | 72 | 12 / 11 | +1 | -2 | -1 |
| Grammar → Open | 96 → 56 | 51 → 30 | 56 | 0 / 0 | 0 | -21 | -21 |
| After → Before | 76 → 76 | 37 → 44 | 76 | 8 / 1 | +7 | 0 | +7 |
| Natural → Reversed | 80 → 72 | 56 → 25 | 72 | 12 / 39 | -27 | -4 | -31 |

<details>
<summary>All sixteen interfaces</summary>

The first symbol is 0 or A regardless of which bit it encodes.
Capped counts are included among invalid responses. Each arm has
48 selection calls, 12 control calls and 12 informative flag pairs.
An exact pass requires all eight selection answers correct for a role.
A qualified pass additionally requires both controls.

| Interface | Valid | Capped | First symbol | Correct | Flag pairs valid / switched / solved | Controls valid / correct | Exact / qualified roles |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 · grammar · after · natural | 48 | 0 | 48 | 24 | 12 / 0 / 0 | 12 / 8 | 0 / 0 |
| 01 · grammar · after · reverse | 48 | 0 | 36 | 26 | 12 / 0 / 0 | 12 / 4 | 0 / 0 |
| 01 · grammar · before · natural | 48 | 0 | 17 | 25 | 12 / 0 / 0 | 12 / 10 | 0 / 0 |
| 01 · grammar · before · reverse | 48 | 0 | 33 | 25 | 12 / 1 / 1 | 12 / 3 | 0 / 0 |
| 01 · open · after · natural | 16 | 0 | 16 | 8 | 4 / 0 / 0 | 8 / 6 | 0 / 0 |
| 01 · open · after · reverse | 17 | 0 | 5 | 10 | 4 / 0 / 0 | 8 / 1 | 0 / 0 |
| 01 · open · before · natural | 32 | 0 | 1 | 17 | 8 / 0 / 0 | 8 / 8 | 0 / 0 |
| 01 · open · before · reverse | 32 | 0 | 17 | 17 | 8 / 1 / 1 | 8 / 1 | 0 / 0 |
| AB · grammar · after · natural | 48 | 0 | 42 | 24 | 12 / 2 / 1 | 12 / 6 | 0 / 0 |
| AB · grammar · after · reverse | 48 | 0 | 32 | 24 | 12 / 0 / 0 | 12 / 6 | 0 / 0 |
| AB · grammar · before · natural | 48 | 0 | 48 | 24 | 12 / 0 / 0 | 12 / 8 | 0 / 0 |
| AB · grammar · before · reverse | 48 | 0 | 32 | 24 | 12 / 0 / 0 | 12 / 6 | 0 / 0 |
| AB · open · after · natural | 29 | 0 | 26 | 15 | 6 / 0 / 0 | 8 / 4 | 0 / 0 |
| AB · open · after · reverse | 31 | 0 | 15 | 16 | 7 / 0 / 0 | 4 / 2 | 0 / 0 |
| AB · open · before · natural | 22 | 0 | 22 | 10 | 6 / 0 / 0 | 8 / 6 | 0 / 0 |
| AB · open · before · reverse | 21 | 0 | 5 | 10 | 5 / 0 / 0 | 4 / 2 | 0 / 0 |

For the next table, the same role must pass with **both** symbol maps.
Each entry counts roles out of six. A control pass on one map and a
selection pass on the other cannot combine to form an all-item pass.

| Alphabet · decoder · placement | Controls | Selection | All items |
|---|---:|---:|---:|
| 01 · grammar · after | 0 | 0 | 0 |
| 01 · grammar · before | 0 | 0 | 0 |
| 01 · open · after | 0 | 0 | 0 |
| 01 · open · before | 0 | 0 | 0 |
| AB · grammar · after | 0 | 0 | 0 |
| AB · grammar · before | 0 | 0 | 0 |
| AB · open · after | 0 | 0 | 0 |
| AB · open · before | 0 | 0 | 0 |

</details>

## Verification and limits

[Lean](Release.lean) checks matched margins, all eight score decompositions,
intersection bounds across maps and the registered verdict. It also
exhibits a case in which greater total accuracy coexists with worse
performance on jointly readable pairs. The collector checked 320 counts
against temporary responses before releasing aggregates. The public
replay cannot recover individual answers or establish their origin.

Six roles share three frozen models. The short response budget, greedy
decoder and one selection template limit generalization. A reply that
contains the right answer in prose can fail the exact-symbol parser.
The experiment measures compliance with this contract and correctness
within it. It does not measure hidden reasoning.

```sh
bash calibration/hermes_desk/p052/check.sh
python -m pytest tests/test_parallax_052.py -q
```
