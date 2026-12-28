# PARALLAX × Hermes VII — The Geometry of Rejected Answers

[Frozen plan](https://github.com/DeepNeuron/open-recursion/blob/7265bf28f4645cae984e8b7980eef3a91d3634ea/prereg/PRE-5828.yaml) · [Methods](METHOD.md) · [Count audit](TABLES.md) · [Case ledger](ledger.csv) · [Result record](../../../results/RES-5828.yaml)

**The six roles gave the same correct answer and still disagreed about which alternative came next.** On the 84 cases meeting the competence check for every role, the original rankings of the three rejected digits differed in 56. Perfect agreement on the winner leaves considerable room for disagreement below it.

Could we recover that order by taking away the winner and observing pair choices? Only **169 of 672 cases (25.15%)** passed the entire test. [H-5828](../../../hypotheses/H-5828.yaml) required a strict majority for each of three frozen models. All three missed it.

## A case where all six were right

The reader saw an obsolete binding J=4 late, then four copies of J=2. Every role answered 2. We crossed out 2 in the original score vector and ranked the survivors. Separately, we recomputed each pair choice in both display orders, reconstructed a ranking from those choices alone and tested the prediction on two held-out lists of all three alternatives.

| Role | Original order after removing 2 | Inferred from pairs | Triple 1,3,4 | Triple 4,3,1 |
|---|---|---|---:|---:|
| quotes | 4 > 3 > 1 | 4 > 3 > 1 | 4 | 4 |
| charts | 4 > 1 > 3 | Reversal | 4 | 4 |
| momentum | 1 > 4 > 3 | 4 > 1 > 3 | 4 | 1 |
| tape | 4 > 3 > 1 | 4 > 3 > 1 | 4 | 4 |
| scanner | 4 > 1 > 3 | Reversal | 1 | 1 |
| alerts | 1 > 3 > 4 | Reversal | 4 | 1 |

This example was selected after analysis to illustrate four different original orders. In the charts role, the pair [1,3] elicited 1 and [3,1] elicited 3. There is no single strict ranking that can produce both choices for that pair.

## Registered test

Each of six desk roles saw four keys, four possible truths and seven histories, including every possible obsolete code at both timings and a clean reference. We used the same pinned Nous Research Hermes skill registry and frozen model families as Hermes VI. All 672 sequences entered the primary test, including the incorrect plain answer. Each sequence supplied 13 readouts, for **8,736 choices**.

| Model, two roles each | Original correct | Consistent order | Exact order | Both tests passed |
|---|---:|---:|---:|---:|
| Qwen2.5 0.5B | 224 | 95 | 34 | 32 |
| Qwen3 0.6B | 224 | 127 | 87 | 80 |
| SmolLM2 360M | 223 | 150 | 60 | 57 |
| **Total** | **671** | **372** | **181** | **169** |

Every model had 224 cases. A pass requires exact agreement with the original ranking below the top **and** correct prediction of both held-out three-option winners. The per-model threshold was 113. Always ordering the survivors numerically upward gave 95 joint passes overall. Ordering downward gave 102. Those reference rules do not alter the registered criterion.

### Where the reconstructions failed

- **300 display reversals.** At least one pair switched winners when its display was reversed. There were 347 such pairs out of 2,016.
- **Zero stable cycles.** Whenever all three pairs were stable, they fit exactly one strict order. This says nothing about what would happen on larger menus.
- **191 different rankings.** A strict order existed but differed from the fixed-score ranking.
- **12 failed predictions after exact reconstruction.** The original order was recovered, but at least one triple chose another digit.

The pair winner predicted both held-out choices in 327 of the 372 cases with a strict order (87.9%). Only 181 of those 372 orders reproduced the full ordering of the original alternatives. Prediction of a new menu and reconstruction of the original scores are distinct tests.

### Why the readout matters

Removing the top digit from an unchanged score vector reveals the next score by definition. Pair menus change the text seen by the model and restrict the allowable outputs. Even when every digit was still available, adding a full menu changed the top choice in 191 of 1,344 presentations. In 3,409 of 4,032 pair queries and 1,135 of 1,344 triple queries the highest-scoring digit among the four original candidates was outside the displayed set. These are **forced choices**. The experiment does not show what the reader would spontaneously volunteer.

## Equal top answers across roles

A role–key combination qualified only if all 28 original answers were correct across every truth and history. Twenty-three of 24 qualified. The sole exclusion was momentum on L, where the reader answered 3 instead of 2 once. J, K and M were eligible for all six roles. The [15 role comparisons](TABLES.md) use the actual intersection of qualifying keys for each pair.

The following descriptive summaries of the registered comparisons were added after seeing the results. Among 84 cases shared by all six, 28 had one original loser order, 50 had two, four had three and two had four. Across matched role pairs, the original rankings differed in 22/308 comparisons within a model and 511/1,232 across different models. Among cases where both roles admitted a strict inferred order, the corresponding differences were 3/139 and 161/375. Reusing cases and weights makes these comparisons dependent. These differences do not isolate an architectural cause.

## The obsolete code moved up the list

When the correct answer won, how often was the digit shown earlier in the wrong association next in line? On eligible keys, the masked runner-up matched the obsolete digit in 156/276 early cases and 135/276 late cases. A clean ranking counted against every possible obsolete label matches 92/276 by construction. The input still contained the earlier association.

**Additional paired audit.** Restrict to the same cases on both sides where the six pair choices produced a strict order. Count whether the obsolete digit came first among the three alternatives.

| Timing | Eligible with order | Original first | Inferred first | Gained first | Lost first |
|---|---:|---:|---:|---:|---:|
| Early | 129 | 72 | 111 | 39 | 1 |
| Late | 168 | 82 | 161 | 79 | 0 |

The late comparison is especially informative. In 79 cases the obsolete digit led the inferred ranking although it was not the original runner-up. Treating every elicited fallback as evidence of a pre-existing preference would misclassify those cases. Selection on stable pairs, the changed wording and the hard output constraint all limit interpretation. We did not measure lasting beliefs, weight changes or which prior examples a model encountered in training.

## Verification

[Ordering.lean](Ordering.lean) proves the exact obstruction to a unique strict order, why a winner alone cannot identify lower ranks, and why filtering an ordered list preserves the relative order of survivors. An additional finite theorem gives the fewest edits needed for consistency. Every reversed pair requires one edit. With no reversals, a cycle requires two. Here that totals 347 edits to 4,032 displayed pair choices. No abstention was filled in.

[Replay.lean](Replay.lean) reconstructs by enumerating possible orders separately from the Python win counts. The two implementations agreed on all 8,736 choices, 672 masks and reconstruction results, 24 gates, three model partitions and verdict. [Contrast.lean](Contrast.lean) checks the additional role and timing contrasts. All plain and isolated-pair repeat vectors were identical, and no top-score ties occurred.

The [raw scores](responses.csv), [machine summary](scores.json) and [replication instructions](METHOD.md) accompany this report. GPT-6 (Codex) implemented and ran the study at Deep Prasad's request. Both computational checks share authorship. Lean verifies the finite claims and arithmetic on archived inputs. Independent replication would require fresh inference.
