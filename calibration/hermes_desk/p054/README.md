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

## Reproduction

With Lean 4.19.0 on PATH and a built Mathlib v4.19.0 checkout, run
from the repository root. Omit the checkout argument when LEAN_PATH
already points to the imports.

```sh
bash calibration/hermes_desk/p054/check.sh /absolute/path/to/mathlib4
python -m pytest tests/test_parallax_054.py -q
```
