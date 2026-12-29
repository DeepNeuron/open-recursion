# PARALLAX-047 · Teach-back in the agent’s own terms

[Repeat hypothesis](../../../../hypotheses/H-6747.yaml) · [Repeat plan](../../../../prereg/PRE-6747.yaml) · [Prompts](panel.py) · [Scoring](Teach.lean)

The first panel constrained each answer to two letters. It could
miss a useful explanation. This separate follow-up asks for an analogy,
a mapping, an invented example of improvement with partial loss, and a
counterfactual where only the quality of shared work changes.

1. Each role teaches once without assistance, revises with a fixed
   lesson and a human-designed teach-back instruction, then starts over
   with the original request. It chooses its own vocabulary.
2. A different frozen model reads just the resulting lesson, inside a
   quoted field in a fresh request. It also takes the same test without
   a lesson and with the source rule. Every listener has four paired
   cases. Answers are scored on all 24 pairs per condition.
3. Judge the teaching separately. Can a reader point to a starting state,
   an immediate high point and a later state in the teacher's analogy?
   Can the reader recompute both changes from its numbers? Would changing
   only the shared product leave both answers intact? Can the reader use
   that account on a new example? Mark missing evidence as missing.

These questions are for private human review. No human ratings enter
the registered test. We cannot infer what concepts a model represents
internally. Comparing the retained and reset conditions bundles a prior
draft with corrective feedback. A weak listener can obscure a good lesson.

Public results contain aggregate counts. The runner discards listener
answers after Lean rescoring. It seals the twelve synthetic teaching
cards for private reading using a one-time recipient certificate. No
private conversation is included in the exercise. A reproduction needs
its own recipient certificate. The collection job runs once.

## Listener results

[PRE-5747](../../../../prereg/PRE-5747.yaml) ended in a
[failed execution](../../../../results/RES-5747.yaml). The collector
released nothing. The first diagnostic cannot identify which stage
failed. The separate [technical repeat](../../../../prereg/PRE-6747.yaml)
sent chat requests directly to the same local llama.cpp runtime. It
kept the six roles, input digest, model files, scoring and thresholds.
No output of the first attempt entered this result.

[Record](../../../../results/RES-6747.yaml) · [Aggregates](pooled.json) · [Run](https://github.com/DeepNeuron/open-recursion/actions/runs/52200609092)

| Lesson given to listener | Pairs /24 | Exact /48 | Flips /24 |
|---|---:|---:|---:|
| None | 5 | 12 | 3 |
| Written after reset | 5 | 12 | 2 |
| Written with draft and feedback | 6 | 12 | 1 |
| Direct rule | 6 | 12 | 0 |

**This refutes H-6747 on the registered panel.** The retained lesson
needed to beat reset, no lesson and the constant answer score of six.
It gained one pair and lost none versus reset. A flip
means the answer changed when only the shared score changed. A pair
requires both directions correct at both values of that score.

After cleaning, 6/6 retained explanations differed from their
reset versions. Draft and reset differed on 4/6 repeats.
Of 18 generations, 0 were blank and 10 hit the token cap.
The run used 210 calls and 34,058 tokens. Text changes can
include superficial rewording. Neither similarity nor difference
establishes the quality of a conceptual mapping.

All four conditions gave exactly 12 correct presentations out of 48.
The one-pair difference therefore reflects how those correct answers
were distributed across pairs. It does not establish greater accuracy.
The direct rule also tied the constant baseline.

The 520-character limit was reached in 11 of the 12 teaching texts
sent to listeners, independently of the generation token limit. This
additional descriptive count comes from the teaching packet. Some
explanations end mid-sentence. The result measures what a listener
could use within the specified limits. It cannot settle whether a
complete explanation would have conveyed the idea.

The [collector](https://github.com/DeepNeuron/open-recursion/blob/ef1faa5faf10f2d42020b6d946b503f9e995513b/.github/workflows/parallax-047-teachback.yml)
used Lean to recompute the 14 listener counts before release. The
one-time trigger has been retired. Public replay checks the four
directions, score bounds, paired balance and decision from the margins.
It cannot recover the private answers or judge analogies.

```sh
bash calibration/hermes_desk/p047/teachback/check.sh
python -m pytest tests/test_parallax_047_teachback.py -q
```
