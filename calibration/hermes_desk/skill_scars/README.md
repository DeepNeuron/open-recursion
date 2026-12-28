# PARALLAX × Hermes VI — The Scars of Learning

[Plan frozen before collection](https://github.com/DeepNeuron/open-recursion/blob/3d6cc3f61103e2bdaa18f4cd1590e3da19ea0b54/prereg/PRE-5827.yaml) · [Methods](METHOD.md) · [Every inclusion and exclusion](TABLES.md) · [Result record](../../../results/RES-5827.yaml)

**Did interference bring back the particular mistake a model made before correction?** In the late-exposure condition, short interference brought back the old code 14 times. The other wrong code appeared just as often. Long interference produced nine returns and ten other errors. [H-5827](../../../hypotheses/H-5827.yaml) is refuted on the registered panel.

There is a more fundamental limitation. The registered rule matched individual correct answers. An exploratory check found that the models usually gave the same answer after the examples disappeared, even when we changed which digit was correct. The experiment does not resolve whether an old mistake can resurface through interference in a genuinely retained skill.

## Five paths through three learning histories

Suppose the correct answer to F is 1. Give the reader the wrong code 2 early or late, then correct it. Repeat both histories with the wrong code 3. Compare with a clean history that never assigned F a wrong code. Testing both alternatives makes a fixed preference for 3 count equally for and against a return to the old error.

The six Hermes desk roles ran on three frozen models. We queried each of eight keys under each of three possible truths in every role, giving 144 blocks, 720 sequences and 7,200 three-way decisions. Each probe ran on a separate branch. No answer was written into the next query.

After correction the reader processed identical neutral text. We deleted the entire history and all its attention-cache entries, retaining only the internal state at the neutral positions. The challenge supplied unrelated codes with none of the three candidate digits. A further full reset rebuilt the neutral positions from scratch. That control removes the last history channel. All corresponding reset choices and recorded logits agreed across histories, including after interference.

## Registered result

Of the 144 blocks, 138 reproduced all four assigned wrong answers. Of those, 135 then answered correctly on all five paths with the correction visible. Only 41 stayed correct across all five after example removal. That cleared the minimum of 12 blocks and two families. All three families contributed. See the [role counts](TABLES.md).

| History | Placeholder rows, old / foil | Three numeric rows, old / foil | Nine numeric rows, old / foil |
|---|---:|---:|---:|
| Early | 4 / 4 | 11 / 12 | 9 / 9 |
| Late | 5 / 5 | 14 / 14 | 9 / 10 |
| Clean | 4 / 4 | 11 / 11 | 9 / 9 |

Each cell partitions the errors among **82 comparisons**. For example, 54 late responses were correct after short interference. The clean path was read once per block and evaluated against both possible error labels. Its balance is automatic. No matched early or late pair returned **both** of its assigned old errors under either numeric challenge.

| Required late advantage | Short | Long |
|---|---:|---:|
| Old over foil | 0.00 pp | −1.22 pp |
| Old over early old | +3.66 pp | 0.00 pp |
| Old over clean reference | +3.66 pp | 0.00 pp |
| Old minus foil over length-matched sham | 0.00 pp | No long sham |

All seven differences had to reach five percentage points. None did. These are exact descriptive comparisons for this panel. Roles sharing a model and repeated tests on a key are dependent.

**One apparent return.** In the quotes role, F=1, the late paths initially answered 2 and 3 respectively. Both corrected to 1 and stayed at 1 after removal. Short interference then produced 3 in both paths. Examining only the path that had seen 3 would make this look like specific recurrence. The paired path had seen 2 and made exactly the same mistake. Both answered 1 on the separate long branch.

## Exploratory audit after seeing the result

**Matching an answer can select for guessing.** Among the 41 admitted blocks the correct digit was 1 in 36, 2 in five and 3 in zero. No role–key pair passed for every truth. Even full reset, which knew nothing about the assigned truth, scored 70/82 in each matched schedule. Its full-panel score was 240/720. Full reset therefore diagnoses selection bias in these conditional accuracy numbers.

We held the role and key fixed and required the prior and correction checks to pass for *all three truths* before examining removal. This post hoc subset included 42 of 48 role–key pairs across all six roles. Each of its 210 role–key–path combinations had to answer three different assignments correctly with the correction visible.

| Probe | Correct out of 630 | Same answer for all three truths, out of 210 |
|---|---:|---:|
| Correction visible | 630 | 0 |
| Examples removed | 208 | 199 |
| Placeholder rows | 207 | 202 |
| Short interference | 213 | 195 |
| Long interference | 214 | 195 |
| Full reset, no interference | 210 | 210 |

Perfect correction here follows from selection. The collapse to 33.0% occurred **before** interference. Among the late paths that were still correct immediately after removal, short interference produced 14 old errors and 15 foil errors. Another 57 late paths already had the old error before that challenge and kept it. Branch comparisons use the same starting state, with no feedback between probes.

### The order of the wrong answers

While all 630 answers were correct, the old code often ranked above the other incorrect option. The following exploratory counts use the model's logits, or scores before normalizing probabilities.

| Old digit ranked above foil, out of 252 | Correction visible | Removed | Short | Long |
|---|---:|---:|---:|---:|
| Early | 186 | 123 | 124 | 126 |
| Late | 163 | 127 | 133 | 125 |
| Clean | 126 | 126 | 126 | 126 |

With the examples visible, a correct top answer could hide information about earlier mistakes in the ranking beneath it. The ranking differences shrank after removal. This audit uses the same data and was chosen after seeing the primary outcome. It is a lead for replication, with no claim about an irreversible effect.

## Verification and limits

[Scars.lean](Scars.lean) proves exact cancellation for a history-blind answer, including a consistently wrong one. It also proves that equal internal states cannot yield a selective advantage under a shared deterministic challenge, and gives a counterexample when only the initial answers agree.

[Replay.lean](Replay.lean) recomputes every choice, admission gate, matched count and verdict from the [CSV](responses.csv). [Balance.lean](Balance.lean) separately checks the exploratory audit. The comparison against Python covers all 7,200 choices, 144 block gates, 30 matched count vectors and 48 exploratory output lines. There were no top-score ties. The [full results](scores.json) retain secondary logit gaps and unmatched cohorts.

This is short-term in-context learning on fixed weights. The retained neutral positions are an internal memory channel, so the bare condition removes explicit cues but is not a full state reset. The procedure may destroy the very information needed for competent recall. It cannot establish or rule out training scars. A stronger future test would require discrimination across all assignments **after** example removal, before exposing the reader to interference.

GPT-6 (Codex) ran this author-side study at Deep Prasad's request. Lean checks the mathematics and arithmetic on the archive. Independent empirical replication requires a fresh run. See [reproduction instructions](METHOD.md).
