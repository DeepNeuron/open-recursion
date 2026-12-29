# PARALLAX-053 · Proof Identity and Structural Understanding

[Question](../../../hypotheses/H-5753.yaml) · [Preregistration](../../../prereg/PRE-5753.yaml) · [LeanDuet discussion](https://github.com/Liangebra/leanduet/issues/129#issuecomment-8139790957)

Can a reader identify *which argument was used* when the conclusion
is fixed and the presentation changes? This pilot tests the six desk
roles on public Lean source. It makes no measurement of LeanDuet.

[Source guide for readers](Reading.md) · [Fixed questions](protocol.py)

## One theorem, two routes, two presentations

| Argument | Calculation chain | Named steps |
|---|---|---|
| Count each target exactly once | [Original](../../../research/parallax/orbit129/readings/Pair.lean#L13-L26) | [Rewrite](../../../research/parallax/orbit129/Named.lean#L11-L25) |
| Sum over the image, then extend | [New fourth proof](ImageCalc.lean#L8-L27) | [Original](../../../research/parallax/orbit129/readings/Pair.lean#L28-L46) |

All four prove the same bound. Increasing an exponent can only decrease
or preserve a power with base between zero and one. After this pointwise
comparison, one argument uses a bijection to rewrite the whole sum. The
other sums over the image, then adds nonnegative terms for remaining
targets. See the [mathematical readings](../../../research/parallax/orbit129/readings/README.md).

Remove surjectivity. The original equality by bijection loses a premise.
Both image arguments still work. Remove injectivity instead and all four
bodies fail unchanged. These are properties of these proof scripts.
A failure to elaborate one script leaves open other proofs of the bound.

[Source assembly](sources.py) takes the actual declarations, checks
the signatures, and generates eight deletion experiments. Each expected
failure must match the missing identifier diagnostic. [Lean](Audit.lean)
compares the four theorem types and checks the references and lambda
variables in each elaborated proof. This test uses a small list of
known lemmas. It cannot recognize every equivalent implementation.

## What the roles see

[Protocol](protocol.py) supplies the proof bodies without the signatures,
declaration names or companion explanations. The twelve ordered pairs
include four with the same route, four with different routes in the
same style and four with both features different. Each appears in
both question directions. Four individual route questions and eight
assumption deletions also have paired opposites. Two supplied answers
per direction check whether a role can report Yes and No.

A constant answer gets exactly half the individual items right and
zero pairs right. A style-only rule fails the first eight comparisons.
The primary criterion requires a single role to solve all 48 proof
requests and four controls. If no role passes the controls, the
primary claim stays inconclusive. Subscores report partial success.

Changing polarity also changes wording. A role can exploit lemma names,
the literal occurrence of a hypothesis, length or other cues. A perfect
result would still require transfer tests on new theorems and new routes.
These six roles share three frozen models. Questions reuse four proofs.

## What the readers recovered

[Result record](../../../results/RES-5753.yaml) · [Pooled counts](pooled.json) · [Collection run](https://github.com/DeepNeuron/open-recursion/actions/runs/52229102410) · [Frozen workflow](https://github.com/DeepNeuron/open-recursion/blob/c5086fd1cca0781570ad94cfb248e1ed093b07c8/.github/workflows/parallax-053-inference.yml)

**Four roles passed the supplied controls. None passed the full test.**
That refutes the preregistered prediction on this panel. All 312
requests returned a valid answer. The run used 89,636 tokens. The
controls account for 24 requests. The other 288 form 144 pairs.

| Question | Valid | Yes | Correct | Switched | Both correct | Perfect roles |
|---|---:|---:|---:|---:|---:|---:|
| Same argument, different style | 48/48 | 41 | 31/48 | 7/24 | 7/24 | 1/6 |
| Different arguments, same style | 48/48 | 42 | 18/48 | 6/24 | 0/24 | 0/6 |
| Different arguments and styles | 48/48 | 43 | 19/48 | 5/24 | 0/24 | 0/6 |
| Identify the route | 48/48 | 39 | 27/48 | 7/24 | 5/24 | 0/6 |
| Remove surjectivity | 48/48 | 32 | 24/48 | 0/24 | 0/24 | 0/6 |
| Remove injectivity | 48/48 | 32 | 24/48 | 0/24 | 0/24 | 0/6 |
| Supplied answers | 24/24 | 16 | 20/24 | 8/12 | 8/12 | 4/6 |

A pair asks the same role about the same evidence twice, reversing
which answer is correct. “Switched” counts all Yes/No changes, including
changes in the wrong direction. A perfect role gets every pair in that
row right. No role passed all comparisons, both deletion groups or
the entire set of proof questions, even before requiring the controls.

**An apparent success on rewriting did not carry over to distinguishing
routes.** One role answered all eight questions in the first row
correctly. Across the panel, when the argument
changed, there were zero fully correct pairs out of 48, including
the 24 where the writing style also changed. All eleven switches on
different arguments were in the wrong direction. A rule that always
answers “Yes” to “same route” and “No” to “different routes” would also pass the entire first row.

**A score of 50% masked a failure on every assumption deletion.** For
each of the 48 removal cases, the role gave the same answer to
“Will this proof still compile?” and “Will this proof fail to compile?”
That guarantees 48 correct individual replies out of 96 regardless of
which proofs actually compile. Lean checked that two of eight distinct
edits compile and the other six fail at the expected identifier.

### Why individual accuracy hides the pattern

Across all proof questions, 119 pairs repeated the same label, 12
switched correctly and 13 switched incorrectly. This yields
119 + 2 × 12 = **143 correct replies out of 288**. Only **12/144**
pairs were fully correct. [The Lean identity](Release.lean) gives
one hit per valid pair, plus one for a correct switch or minus one
for a reversed switch. This accounting needs both answers to be valid.

These measurements leave several explanations open, including difficulty
with question polarity, a preference for Yes (229/288 proof replies)
and trouble following the mathematics. The supplied controls only test
direct compliance. A useful next control would give the compile result
explicitly and ask both questions with the same wording.

The collector checked all 46 counts in Lean before discarding individual
predictions. [Public replay](replay.py) checks necessary consistency
bounds and the registered verdict. It cannot reconstruct the observations
or certify their origin. This is an author-run experiment.

## Replay

With Lean 4.19.0 on PATH and a built Mathlib v4.19.0 checkout, run
from the repository root. The checkout argument can be omitted if
LEAN_PATH already points to the imports.

```sh
bash calibration/hermes_desk/p053/check.sh /absolute/path/to/mathlib4
python -m pytest tests/test_parallax_053.py -q
```
