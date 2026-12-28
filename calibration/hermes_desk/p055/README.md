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

## Results

[Record](../../../results/RES-5755.yaml) · [Counts](pooled.json) · [Run](https://github.com/DeepNeuron/open-recursion/actions/runs/52235010875) · [Frozen workflow](https://github.com/DeepNeuron/open-recursion/blob/b6e9965f671da9d3893d2765c245a74fd9fb8cc9/.github/workflows/parallax-055-inference.yml)

**The prediction was refuted on this panel.** Six of the 24
role–object combinations passed the plain literal table. None of
those six passed all four invented dictionaries. In fact, no reader
completed even one invented four-answer table, so the result did
not depend on the stricter sixteen-answer threshold. All 2,028
replies were valid. The run used 152,648 tokens.

**Reordering moved more answers than reversing meaning.** On plain
invented claims, exchanging meanings changed 12 of 192 answers. Seven
switches got both replies right and five got both wrong. Exchanging
only the order of the definitions changed 44 of 192 answers. No
plain four-prompt group followed both change rules. With two
negations, two groups followed the pattern. The pattern alone cannot
tell us whether the answers were right.

**Double negation could mask a missed reversal.** In the literal
condition 49 of 96 sequences had correct answers at both ends.
Only 28 of those got the middle question right too. In the other
21 the answer stayed fixed across all three questions. On doubly
negated literal claims 95 of 96 replies were Yes.

### What 50% meant under single negation

An additional finding emerged after collection. Each invented
condition scored 48 of 96 replies right under single negation. Each
had zero correct term pairs and zero correct state pairs. Together
these margins imply **one repeated reply per role and object across
all sixteen invented prompts** at this depth.

Here is why. Each table has two Yes and two No targets arranged
diagonally. With no correct row or column, at most two cells can
be right. Forty-eight hits in 24 tables saturate that bound. Each
table therefore has exactly two correct cells on one diagonal.
The two wrong cells must carry the same reply as the right ones.
All four replies are identical. There were 32 Yes replies per
condition, so eight tables were all Yes and sixteen were all No.
All 192 map comparisons and all 192 order comparisons preserved
the label, linking the four tables for each role and object.

[Lean](Constant.lean) proves the table bound and the equality case.
[Replay](replay.py) instantiates them for the four published margins.
The final link across dictionaries follows from the two perfect
agreement counts. This is a statement about answer patterns. It
does not imply a reader used a fixed internal strategy.

### Scores by vocabulary

The first four columns after vocabulary count passes out of 24
role–object combinations. A depth requires four correct replies.
“All 12” requires all three depths on the same object. The final
three columns each count sequences out of 96, one per role, object,
fact and term. A constant sequence repeats one valid label at all
three depths. Its endpoints can both be correct.

| Vocabulary | Plain | Single | Double | All 12 | Ends right | All three right | Constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal | 6 | 0 | 0 | 0 | 49 | 28 | 40 |
| Familiar | 0 | 0 | 0 | 0 | 39 | 15 | 45 |
| Familiar with definitions | 0 | 0 | 0 | 0 | 41 | 22 | 36 |
| New A | 0 | 0 | 0 | 0 | 37 | 14 | 45 |
| New B | 0 | 0 | 0 | 0 | 35 | 13 | 44 |
| New A reordered | 0 | 0 | 0 | 0 | 30 | 9 | 42 |
| New B reordered | 0 | 0 | 0 | 0 | 30 | 9 | 41 |

A uses the listed meanings. B exchanges them. Reordering reverses
only the two clauses of the glossary.

### Matched passes

Each column counts the same role and object passing every named
table at that depth, out of 24. The last cell of the plain row
determines the primary test together with the literal baseline.

| Depth | Literal and familiar | Familiar and defined | A and B | A and B reordered | All four | Literal and all four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain | 0 | 0 | 0 | 0 | 0 | 0 |
| Single negation | 0 | 0 | 0 | 0 | 0 | 0 |
| Double negation | 0 | 0 | 0 | 0 | 0 | 0 |

### What changed when the dictionary changed?

| Depth | Same after swap | Same after reordering | Switched and preserved |
| --- | ---: | ---: | ---: |
| Plain | 180 | 148 | 0 |
| Single negation | 192 | 192 | 0 |
| Double negation | 169 | 161 | 2 |

The first two columns count equal valid labels out of 192 paired
comparisons each. A reader should change when meanings swap and
stay fixed when clauses reverse order. The last column counts how many
of 96 four-prompt groups obey both rules, regardless of correctness.
A reader that systematically assigns the wrong meaning can still
show the right pattern.

### Descriptive check on switch direction

| Depth | Unchanged | Switched correctly | Switched incorrectly |
| --- | ---: | ---: | ---: |
| Plain | 180 | 7 | 5 |
| Single negation | 192 | 0 | 0 |
| Double negation | 169 | 12 | 11 |

Each row compares 192 pairs with opposite meanings and both answers
valid. A repeated label earns one hit. A switch earns two hits if
both labels are correct and zero otherwise. Thus the number of
correct switches is (hits − unchanged) / 2. This additional breakdown
uses the registered counts. It was derived after registration and
does not affect the verdict. [Lean identity](Release.lean)


<details>
<summary>Response counts, term pairs and state pairs</summary>

| Vocabulary | Depth | Valid | Yes | Correct | Term pairs | State pairs | Tables |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal | Plain | 96 | 80 | 64 | 16 | 16 | 6 |
| Literal | Single negation | 96 | 44 | 52 | 7 | 7 | 0 |
| Literal | Double negation | 96 | 95 | 49 | 1 | 1 | 0 |
| Familiar | Plain | 96 | 67 | 51 | 7 | 4 | 0 |
| Familiar | Single negation | 96 | 46 | 46 | 6 | 0 | 0 |
| Familiar | Double negation | 96 | 86 | 48 | 2 | 1 | 0 |
| Familiar with definitions | Plain | 96 | 81 | 51 | 8 | 3 | 0 |
| Familiar with definitions | Single negation | 96 | 36 | 46 | 2 | 0 | 0 |
| Familiar with definitions | Double negation | 96 | 89 | 49 | 3 | 1 | 0 |
| New A | Plain | 96 | 74 | 48 | 4 | 2 | 0 |
| New A | Single negation | 96 | 32 | 48 | 0 | 0 | 0 |
| New A | Double negation | 96 | 69 | 49 | 5 | 1 | 0 |
| New B | Plain | 96 | 75 | 49 | 3 | 2 | 0 |
| New B | Single negation | 96 | 32 | 48 | 0 | 0 | 0 |
| New B | Double negation | 96 | 65 | 49 | 4 | 3 | 0 |
| New A reordered | Plain | 96 | 74 | 48 | 7 | 2 | 0 |
| New A reordered | Single negation | 96 | 32 | 48 | 0 | 0 | 0 |
| New A reordered | Double negation | 96 | 63 | 47 | 5 | 2 | 0 |
| New B reordered | Plain | 96 | 77 | 49 | 8 | 2 | 0 |
| New B reordered | Single negation | 96 | 32 | 48 | 0 | 0 | 0 |
| New B reordered | Double negation | 96 | 60 | 48 | 3 | 2 | 0 |

Each row has 96 requests, 48 term pairs, 48 state pairs and 24
tables. A pair or table counts only when all replies are correct.
The same answers feed multiple columns.

</details>

On the copy controls, 12/12 replies were valid, 9/12 were
correct and 3/6 roles copied both labels. These controls remain
separate from the primary comparison.

## Verification limits

The [collector](collect.py) checked all 184 counts against temporary
coded predictions in Lean before releasing aggregates. Public replay
checks necessary bounds, matched intersections and the verdict.
[Lean](Release.lean) connects the four dictionary indices to the truth
rule and proves that an inverted reader can track the required changes.
Individual replies were discarded. The public checks cannot reconstruct
the data or establish their origin.

This author-run panel uses a constrained label grammar, contextual English
paraphrases and nested “it is not the case that” phrases. The plain
literal advantage is compatible with word matching. The measured
contrast also includes changes in wording, tokenization, position and
length. It does not isolate an internal mechanism or justify a general
claim about semantic competence.

## Reproduction

With Lean 4.19.0 on PATH, run from the repository root.

```sh
bash calibration/hermes_desk/p055/check.sh
python -m pytest tests/test_parallax_055.py -q
```
