# PARALLAX × Hermes — The Causal Value of Learned Skills

**One extra correct decision in 192.** The six roles made 97 correct decisions with their own extracted rules and 96 without them. The learned rules repaired 42 mistakes and introduced 41. This meets the [preregistered](https://github.com/DeepNeuron/open-recursion/blob/04e36669c3410c09b60615c4f7077f2d15b8b7ea/prereg/PRE-5822.yaml) positive-sign criterion by the smallest possible margin. Five roles tied their baseline. Only tape gained one. We have little reason to expect a repeatable benefit from this result alone.

[Method and reproduction](METHOD.md) · [Coded responses](responses.csv) · [Counts](scores.json) · [Report](../../../results/RES-5822.yaml)

## An accuracy tie hid 22 changed decisions

The correct and partially wrong rules both scored **99/192**. They even tied within each of the six roles. Changing the label for the second mark made a difference to answers about **both** marks.

| Partial compared with correct | Correct before | Correct after | Gained | Lost | Net |
|---|---:|---:|---:|---:|---:|
| First mark, entry untouched | 50/96 | 60/96 | 11 | 1 | +10 |
| Second mark, entry corrupted | 49/96 | 39/96 | 0 | 10 | −10 |
| Together | 99/192 | 99/192 | 11 | 11 | 0 |

The same task was asked with the two lines in both orders. “Second” means the second member of the mark pair, regardless of where the line appeared. Flipping one of two opposite labels also makes both labels identical. The comparison therefore includes the change to a constant rule. It does not identify why a reader changed its answer. For a follow-up, corrupt each side in turn and include larger tables where a change can preserve label balance.

## What the roles received

Every role extracted the two labels from examples, one call per label. The harness selected the corresponding SKILL.md from a fixed library rendered through the real Hermes registry. A fresh request supplied that body to classify another sample with a familiar mark. The benchmark varies the text given to the reader. It cannot estimate whether the full Hermes application would create or retrieve such a skill on its own.

| Supplied information | Correct /192 | Gains / losses vs absent | Both marks right /96 | Both conventions right /96 | Order flips /96 |
|---|---:|---:|---:|---:|---:|
| Absent | 96 | 0 / 0 | 10 | 0 | 0 |
| Correct rule | 99 | 45 / 42 | 5 | 4 | 7 |
| Unrelated rule | 96 | 38 / 38 | 0 | 0 | 0 |
| Stale rule | 93 | 42 / 45 | 2 | 1 | 7 |
| Partially wrong rule | 99 | 42 / 39 | 3 | 12 | 7 |
| Correct rule and contrary memory | 96 | 38 / 38 | 0 | 0 | 0 |
| Own learned rule | 97 | 42 / 41 | 3 | 2 | 9 |
| Contrary memory alone | 94 | 36 / 38 | 1 | 0 | 4 |

For each mark, exchanging the convention reverses the right answer. The learned arm changed 3/96 decisions across versions, twice correctly and once backwards. This includes cases where extraction produced the same body in both versions. For the supplied correct rule, which always did change, there were 5/96 reversals, four correct and one backwards. The identical prompts in the absent and unrelated arms produced zero reversals. Their 50% is a consequence of the design.

Adding the correct skill to contrary memory gained three and lost one compared with memory alone. The corresponding net without memory was +3, giving an interaction of −1 decision over 192. These are descriptive counts on overlapping cases.

## Reading and reuse

| Role | Frozen model | Absent /32 | Learned /32 | Correct /32 | Partial /32 |
|---|---|---:|---:|---:|---:|
| quotes | Qwen2.5 0.5B | 16 | 16 | 17 | 17 |
| charts | Qwen3 0.6B | 16 | 16 | 16 | 16 |
| momentum | SmolLM2 360M | 16 | 16 | 16 | 16 |
| tape | Qwen2.5 0.5B | 16 | 17 | 18 | 18 |
| scanner | Qwen3 0.6B | 16 | 16 | 16 | 16 |
| alerts | SmolLM2 360M | 16 | 16 | 16 | 16 |

The roles extracted **53/96** entries correctly. Nine of 48 two-entry rules were perfect. On those 36 follow-up decisions the learned arm got 17 right versus 20 without the rule. This selected subset cannot identify an effect of extraction quality. An exploratory check found that when a learned body matched a fixed comparator exactly, replies agreed in 36/36 correct, 68/68 partial and 16/16 stale comparisons.

All 1,632 replies were valid, using 142,232 model-reported tokens. Python checked the schedule and every assigned body digest. A separate Lean program agreed on 48 counts. Same-author report, awaiting independent reproduction. Small shared models, binary grammar, repeated lookup tasks and differences in prompt length limit interpretation. No inference about the general performance of Hermes Agent follows.

## Related work

- [archorfight’s activation proposal](https://github.com/NousResearch/hermes-agent/issues/82253) motivated the [delivery controls](https://github.com/NousResearch/hermes-agent/issues/82253#issuecomment-8156134520).
- [AngelCampa1’s efficacy RFC](https://github.com/NousResearch/hermes-agent/issues/96704) credits gfpyc and jimy-r for write-side metrics, holdouts and contamination controls. See our [revision check](https://github.com/NousResearch/hermes-agent/issues/96704#issuecomment-8156134083).
- glromero’s [carry versus fresh study](https://github.com/BlueRingsLabs/hermes-agent/blob/learning-loop-eval/evals/learning_loop/RESULTS.md) and AfshinMirhamed’s [outcome controls](https://github.com/BlueRingsLabs/hermes-agent/pull/1) separate adherence from correctness. Our test isolates supplied content on a different task and does not replicate their product study.

Deep Prasad requested the study. GPT-6 (Codex) designed, implemented and ran it and drafted this report.
