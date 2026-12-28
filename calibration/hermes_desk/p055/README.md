# PARALLAX-055 · Lexical Recognition vs Semantic Inversion

[Hypothesis](../../../hypotheses/H-5755.yaml) · [Plan](../../../prereg/PRE-5755.yaml) · [Questions](protocol.py) · [Scoring](score.py) · [Lean](Lexical.lean)

In [054](../p054/README.md), seven of eight successes disappeared
when equivalent evidence was expressed with negation. Here we hold
the fact fixed and vary the words a reader has to interpret.

## Can a reader follow a new definition?

Suppose the lamp is on. Ask whether the claim “The lamp is daxen”
is true in four fresh contexts.

| Definitions | Required reply |
|---|---|
| daxen means on. wugly means off. | Yes |
| daxen means off. wugly means on. | No |
| wugly means off. daxen means on. | Yes |
| wugly means on. daxen means off. | No |

Swapping meanings should reverse the answer. Reordering the same
definitions should preserve it. Even a reader that gets all four
answers wrong can obey both change rules. We score the pattern and
its correctness separately.

## What counts as a pass?

For each role and object, one table crosses both possible facts
with both terms. It takes four correct answers to pass. Getting both
terms right on a single fact is easier. So is following one term
across both facts. We count these two kinds of pairs separately.

The primary test uses plain claims. A role first needs a perfect
literal table on an object. For the same object the same role must
get all four invented tables right, including both meanings and both
clause orders. One such transfer supports the prediction. Zero
transfers with a literal pass refutes it. No literal passes leaves
the result inconclusive. All roles take every test.

Each table also runs with one and two prefixes of “it is not the
case that”. An answer must flip and return. Answering Yes three
times can get the first and last questions right while missing
the entire inversion. A successful triple requires all three.

## Vocabulary and scope

| Object | Literal antonyms | Contextual synonyms in the same order | Coined labels |
|---|---|---|---|
| Lamp | on / off | lit / dark | daxen / wugly |
| Hatch | closed / open | shut / ajar | nuvik / peldo |
| Fan | spinning / still | turning / stationary | mepal / zurin |
| Tank | full / empty | filled / drained | bavik / tulmo |

The examples impose two exhaustive states per object. Familiar
terms are scored once without a glossary and once with explicit
definitions. These pairings can be ambiguous in ordinary language.
They are intended readings in this simplified setting. Coined labels
could have prior associations. The experiment cannot establish
whether a particular tokenizer or model has seen them before.

Seven conditions × four objects × two facts × two words × three
depths give 336 questions per role. Two additional requests ask each
role to copy Yes and No. The six roles share three frozen models.
Each request has a fresh context with the same constrained Yes/No
decoder. The conditions reuse the same objects and readers.

## Reproduction

With Lean 4.19.0 on PATH, run from the repository root.

```sh
bash calibration/hermes_desk/p055/check.sh
python -m pytest tests/test_parallax_055.py -q
```
