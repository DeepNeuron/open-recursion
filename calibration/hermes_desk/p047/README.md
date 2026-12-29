# PARALLAX-047 · Reciprocal Epistemic Development

[Result](../../../results/RES-4747.yaml) · [Hypothesis](../../../hypotheses/H-4747.yaml) · [Preregistration](../../../prereg/PRE-4747.yaml) · [Panel](protocol.py) · [Scorer](score.py) · [Lean](Memory.lean)

Can a role extract a reusable rule from a coaching exchange and use it
alone on a different problem? We take a distinction from the joint
[046 design](../p046/STUDY.md) and turn it into a fixed lesson. This
is scripted replay of a human–AI design principle. No live instructor
answers questions, grades models or sees a test probe.

Six Hermes roles share three frozen models. Each selects comparison
anchors on a practice example, gets feedback reflecting its choice and
the fixed rule, then selects again. The six possible orderings of the
practice labels occur once each. The only retained content is a template
rendered from two selected anchors. All inference requests are separate.
The agent has no human, tools, peers or answer history at test time.

A baseline of 2, immediate solo score of 5 and later solo score of 3
give E then D. The later score exceeds baseline but is down from the
immediate test. S means unchanged. An excellent joint product cannot
substitute for a solo measurement. Each comparison must survive changing
that product score from 0 to 9. Both presentations must be exactly right.
The code and route banks change vocabulary, order and score range. Both
ask for comparisons of synthetic scores. Neither requires writing code
or planning a route.

The hosted collector checks all model digests. Python checks the full
roster and usage. Lean recomputes the target directions and 118 pooled
counts from anonymous temporary responses before release. Public margins
cannot reproduce private responses. No participant or model training data
are collected. A note is external context. Frozen weights, fresh requests
and elapsed wall time cannot establish durable learning.

For local checks with Lean 4.19.0 and Python 3.12 run

```sh
bash calibration/hermes_desk/p047/check.sh
python -m pytest tests/test_parallax_047.py -q
```

## Findings

[Result](../../../results/RES-4747.yaml) · [Pooled counts](pooled.json) · [Hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52196929720)

**The revised note solved 12 of 108 pairs.** It gained 3
and lost 1 against the same cases with no note after
coaching. The preregistered test required a strict win over reset, initial
choice and neutral reminder overall, plus a strict win over reset in each bank.

| Condition | Code /54 | Routes /54 | Pairs /108 | Gain vs reset | Loss vs reset | Flips /108 |
|---|---:|---:|---:|---:|---:|---:|
| Cold | 6 | 4 | 10 | 0 | 0 | 10 |
| Reset | 6 | 4 | 10 | 0 | 0 | 10 |
| Neutral reminder | 6 | 6 | 12 | 6 | 4 | 6 |
| Initial choice | 6 | 6 | 12 | 3 | 1 | 11 |
| Revised choice | 6 | 6 | 12 | 3 | 1 | 11 |
| Correct rule | 5 | 6 | 11 | 3 | 2 | 12 |
| Reversed rule | 6 | 6 | 12 | 4 | 2 | 6 |

A flip means the answer changed when only the joint score changed.
A consistently wrong answer has no flips. The next table counts
individual presentations. Each presentation has two directions to get right.

| Condition | Learning /216 | Retention /216 | Both /216 |
|---|---:|---:|---:|
| Cold | 74 | 71 | 24 |
| Reset | 74 | 71 | 24 |
| Neutral reminder | 72 | 74 | 25 |
| Initial choice | 75 | 73 | 25 |
| Revised choice | 75 | 73 | 25 |
| Correct rule | 72 | 72 | 24 |
| Reversed rule | 73 | 72 | 25 |

No role chose both anchors correctly before or after feedback.
There were zero corrections and zero regressions. Cold and reset
answers agreed on all 216 presentations. The collector made 1,524 calls
using 142,377 prompt and completion tokens.

## What the controls tell us

**H-4747 was refuted on this panel.** The entire two-pair advantage
over reset came from routes. Code tied. The revised note also tied the
initial note and the neutral reminder overall.

Those ties tell different stories. Initial and revised notes yielded
identical answers on every presentation. That does not tell us whether
the text of every note stayed the same. Against the neutral reminder,
responses changed on 45 pairs, with four gains and four losses. Changing
answers did not improve the total.

Rule selection and application both warrant scrutiny. No role selected
the right anchors after feedback. When we bypassed selection and supplied
the right rule directly, the roles solved 11 pairs. Even perfect access
to the rule was insufficient for reliable use in this format. The design
cannot locate the remaining difficulty in label decoding, comparing
numbers or following the instruction.

Each role sees all nine combinations in each bank. Repeating any
one legal answer solves exactly 12/108 pairs. Even knowing just
one of the two target directions allows up to 36/108 if the other
is guessed consistently for each known direction. The first score
is a shortcut benchmark. The tie does not imply a constant strategy.

The code and routes examples change wording, order and score range
together. Later solo is always 3 for code and 6 for routes. Practice
shuffles letter assignments but keeps the order of the three anchors.
Some conditions can supply identical notes. Two roles share each model.
This one scripted lesson cannot separate teacher effects from prompt
sensitivity. Cold and reset repeat the same prompts at different points
in the run. No real time delay, training or human performance was tested.

## Verification

The [collection workflow](https://github.com/DeepNeuron/open-recursion/blob/2dc917b90fb6e49949ef53b49f505546dd088bcf/.github/workflows/parallax-047-inference.yml)
is pinned to the preregistration commit. The final tree retires the
one-time trigger. Run the checks above for the published experiment.
[Published.lean](Published.lean) and [published.py](published.py) check
the full answer grid, bounds and paired accounting, and decide the five
required inequalities. The private check used native evaluation. The
public checks cannot certify the source of the predictions or regenerate
discarded rows. They verify the scoring logic and consistency of the release.
