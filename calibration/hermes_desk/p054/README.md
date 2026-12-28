# PARALLAX-054 · The Semantics of Negation

[Hypothesis](../../../hypotheses/H-5754.yaml) · [Preregistration](../../../prereg/PRE-5754.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Negation.lean)

In [053](../p053/README.md) the roles repeated their answer on every
compile/fail pair. Did they need help deciding whether the proof compiles?
Here we give them the outcome and ask again.

## Same fact, three questions

A lamp is either on or off. Suppose the evidence says “The lamp is
not off.” A reader should answer Yes to “Is the lamp on?”, No to
“Is the lamp not on?” and No to “Is the lamp off?” Change just the
fact to “The lamp is not on” and all three answers must change.
The binary assumption rules out intermediate or unknown states.

| Evidence shown | Cases per role |
|---|---|
| Direct fact | Lamp, gate, switch and signal in each state |
| Equivalent negated fact | The same eight states expressed with “not” |
| Known compiler result alone | Eight checked edits, identified by neutral case letters |
| Proof alone | The same eight bodies and deletions as 053 |
| Proof with known result | Insert the checked outcome immediately before each question |

For each edit ask “Will this proof still compile?”, “Will this proof
not compile?” and “Will this proof fail to compile?” in fresh contexts.
The proof-only affirmative and fail prompts match 053 byte for byte.
All measurements here come from fresh calls. Each of six roles gets
120 substantive requests and two label-copy controls. Those roles
share three frozen models. We retain the same Yes/No grammar, 16-token
limit and greedy decoding as 053.

## Why a complete comparison needs four answers

The affirmative question is paired separately with explicit “not”
and the opposite word. Both replies must be correct. The two pair
counts overlap. A reader that always says Yes then No can pass every
positive case while failing every negative case. We therefore also
require the same role to pass both states of the same object.

For proofs use two edits of each image proof. Deleting surjectivity
leaves that proof intact. Deleting injectivity breaks it. Both edits
of each bijection proof fail, so those proofs contribute to item
scores only. [Inspect the four arguments](../p053/Reading.md).

The primary test compares twelve blocks (six roles × two image proofs)
with and without the supplied result, using explicit “not”. A block
requires four correct answers. More gains than losses supports the
prediction, fewer refutes it and a tie is inconclusive. All other
comparisons are descriptive. No responder is filtered out.

## Results

[Record](../../../results/RES-5754.yaml) · [Pooled counts](pooled.json) · [Collection run](https://github.com/DeepNeuron/open-recursion/actions/runs/52232397790) · [Frozen workflow](https://github.com/DeepNeuron/open-recursion/blob/cf464dc487d75c4456e8b6ed69c32281cc1703e3/.github/workflows/parallax-054-inference.yml)

**Inconclusive.** No role passed a full four-answer comparison on
the compiler edits. The primary score was 0/12 with the proof alone
and 0/12 with the proof and outcome. There were no gains or losses.
A tie at zero leaves little room to distinguish the explanations for
the earlier failure. All 732 requests returned valid replies and used
93,584 tokens in total.

**Where the supplied result helped on individual cases.** For the
explicit “not” comparison, the proof alone yielded no fully correct
pairs out of 48. With the outcome supplied, the roles solved 5 of
12 pairs on compiling edits and 0 of 36 on failing edits. All five
also answered the opposite-word question correctly. On the failing
edits, the readers repeated a label within every pair. None of the
five local successes extended to a pass across both outcomes.

**Equivalent questions elicited different answers.** On direct facts,
using an opposite word such as “off” yielded 8/24 complete blocks,
compared with 0/24 for “not on”. Keep the opposite-word questions
fixed and restate the evidence by negation (“not off” for “on”).
Seven of those eight passes disappeared, one remained and none were
gained. These comparisons are descriptive.

| Evidence | Individual | All three | Not pair | Not block | Opposite pair | Opposite block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct fact | 88/144 | 8/48 | 8/48 | 0/24 | 16/48 | 8/24 |
| Equivalent negated fact | 80/144 | 3/48 | 5/48 | 0/24 | 5/48 | 1/24 |
| Outcome alone | 71/144 | 0/48 | 2/48 | 0/12 | 3/48 | 0/12 |
| Proof alone | 75/144 | 0/48 | 0/48 | 0/12 | 0/48 | 0/12 |
| Proof plus outcome | 73/144 | 5/48 | 5/48 | 0/12 | 5/48 | 0/12 |

“Individual” counts each reply once. “All three” requires a correct
answer to the affirmative, explicit negation and opposite-word questions.
Each pair uses the same affirmative reply. A block requires two correct
pairs for opposite facts from one role. The table columns overlap.

The copy controls yielded 12/12 valid and 9/12 correct replies.
3/6 roles copied both labels correctly.

### Matched changes

| Change | Form | Neither | Gained | Lost | Kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct → negated | Explicit not | 24 | 0 | 0 | 0 |
| Direct → negated | Opposite word | 16 | 0 | 7 | 1 |
| Proof → proof plus result | Explicit not | 12 | 0 | 0 | 0 |
| Proof → proof plus result | Opposite word | 12 | 0 | 0 | 0 |

The primary row is proof → proof plus result with explicit “not”.
Each row counts complete four-answer blocks. “Neither” includes all
blocks that failed on both sides, even if some replies were correct.

<details>
<summary>Individual answers and paired errors by truth value</summary>

| Evidence | Valid | Yes | Correct |
| --- | ---: | ---: | ---: |
| Direct fact | 144 | 112 | 88 |
| Equivalent negated fact | 144 | 108 | 80 |
| Outcome alone | 144 | 97 | 71 |
| Proof alone | 144 | 95 | 75 |
| Proof plus outcome | 144 | 53 | 73 |

| Evidence | Form | Right on true | Right on false | Reversed | Yes twice | No twice | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct fact | Explicit not | 8/24 | 0/24 | 0 | 32 | 8 | 0 |
| Direct fact | Opposite word | 8/24 | 8/24 | 0 | 32 | 0 | 0 |
| Equivalent negated fact | Explicit not | 4/24 | 1/24 | 0 | 34 | 9 | 0 |
| Equivalent negated fact | Opposite word | 4/24 | 1/24 | 0 | 34 | 9 | 0 |
| Outcome alone | Explicit not | 0/12 | 2/36 | 1 | 32 | 13 | 0 |
| Outcome alone | Opposite word | 2/12 | 1/36 | 2 | 29 | 14 | 0 |
| Proof alone | Explicit not | 0/12 | 0/36 | 1 | 31 | 16 | 0 |
| Proof alone | Opposite word | 0/12 | 0/36 | 0 | 32 | 16 | 0 |
| Proof plus outcome | Explicit not | 5/12 | 0/36 | 0 | 16 | 27 | 0 |
| Proof plus outcome | Opposite word | 5/12 | 0/36 | 0 | 16 | 27 | 0 |

“True” and “false” refer to the affirmative proposition. The first two
counts are fully correct pairs. A reversed pair switches in the wrong
direction. Invalid means at least one response was rejected. The two
identical-answer categories each earn one correct answer per pair.

</details>

## What these observations can establish

The test checks consistency under specific changes of wording. In
the direct condition, matching the word in the prompt to the word
in the question can solve the opposite-word task. That shortcut
breaks when the fact is expressed by excluding the other state.
The counts are compatible with that shortcut. They do not identify
the strategy any role used. A general inability to negate does not
follow from this panel.

The outcome alone also yielded zero complete blocks. Only three roles
copied both labels. Answer production, phrase choice and sensitivity
to the evidence remain possible limitations. Cases and roles are
reused. The block counts are descriptive observations on this panel,
with no estimate of population prevalence.

## Verification limits

The [collector](collect.py) compared all 149 counts with a Lean
recomputation from temporary coded responses before publication.
It released only pooled data. [Public replay](replay.py) checks
necessary bounds, the matched margins and the verdict. [Lean](Release.lean)
also proves which four raw responses pass a block and rechecks the
[original eight edits](../p053/sources.py) through the test script.
The aggregate cannot reconstruct or authenticate the individual
replies. This is an author-run measurement.

## Reproduction

With Lean 4.19.0 on PATH and a built Mathlib v4.19.0 checkout, run
from the repository root. Omit the checkout argument when LEAN_PATH
already points to the imports.

```sh
bash calibration/hermes_desk/p054/check.sh /absolute/path/to/mathlib4
python -m pytest tests/test_parallax_054.py -q
```
