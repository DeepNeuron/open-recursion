# PARALLAX X — The Endogenous Birth of a Concept

At question eight, five explanations remain. All five agree that **reset belongs with aa and ba**, that **a belongs with b**, and that **ab belongs with bb**. They disagree on what the buttons do next. It takes three more experiments to identify the law.

This is a narrow sense of concept formation. The investigator constructs a predictive equivalence on a fixed panel of histories. Nobody supplies the correct grouping, a list of named features, the hidden state or the true transition graph. We supply the language of experiments, a hypothesis class, its size bound, the prediction objective and the right to challenge. There is no evidence here of subjective invention or spontaneous moral agency.

[Registration](../../../prereg/PRE-6830.yaml) · [Results](../../../results/RES-6830.yaml) · [Frozen decisions](decisions.txt) · [Review protocol](#retroactive-review)

## What happened on path 0a8a8029?

Each trial resets a box. Press a word over a and b. Only the final lamp bit is returned. A question is selected before observing its answer. Each possible answer rules out at least one surviving explanation. The selection rule minimizes the larger remaining set, breaking ties by length and then dictionary order. This is a local rule with no claim of globally optimal query cost.

| Trial | Buttons | Lamp | Possible laws | Partitions of seven histories |
| ---: | --- | ---: | ---: | ---: |
| 0 | Unobserved | | 1,054 | 108 |
| 1 | Reset only | 1 | 527 | 108 |
| 2 | a | 0 | 260 | 93 |
| 3 | babb | 0 | 130 | 64 |
| 4 | aa | 1 | 67 | 35 |
| 5 | baaa | 1 | 33 | 16 |
| 6 | b | 0 | 17 | 7 |
| 7 | bba | 0 | 9 | 3 |
| 8 | abab | 0 | 5 | **1** |
| 9 | abaa | 1 | 3 | 1 |
| 10 | abb | 0 | 2 | 1 |
| 11 | abba | 0 | 1 | 1 |

The immediate vocabulary fails here. Both a and ab end dark. Append a to each. The first lights up, the second stays dark. The distinction can be tested even though we have no name for the hidden state. On trial nine, abaa splits the remaining laws three to two. A zero would have falsified the eventual winner. The grouping stabilizes on **seven histories**. Assigning every longer history to a group still requires more information.

## What forces the grouping?

[IX](https://github.com/DeepNeuron/open-recursion/pull/372) tested candidate symmetries. [The Minimum Sufficient Past](../past/) starts with a known transducer. Here we identify behavior from reset queries. The argument uses classical deterministic machine distinguishability and residual equivalence. We claim no new minimization principle.

For each history h, its residual sends a continuation w to the answer after hw. Two histories belong together precisely when their residuals agree. Any representation supporting exact answers for all continuations must separate unequal residuals. Equal residuals stay equal under each button. This gives a coarsest predictive representation up to relabeling. For any nonempty collection of live laws, one common grouping is forced exactly when every pair of laws agrees on every equality of residuals on the panel. Equality of the numerical responses across laws is stronger.

- [Emergence.lean](Emergence.lean) proves that one stable horizon suffices forever. If agreement on words shorter than n still splits at length n, at least n + 2 states are required. The proof builds that many pairwise distinguishable representatives.
- [Recovery.lean](Recovery.lean) applies this bound to a disjoint union. Six available states imply that agreement through length four suffices for **all** words. Within one three-state machine, agreement through length one suffices. Every reachable state has a shortest path of at most two buttons because a repeated state could be removed. Hence the seven histories cover the reachable states. Comparing profiles through length two is conservative. To extend a representative by a button, matching its present and one-button answers to a representative needs at most four presses in total.
- [Limits.lean](Limits.lean) gives a sharp pair. Two clocks light at step one and go dark at steps two and three. Only the cycling clock lights at step four. It also proves that for any finite horizon an unrestricted alternative can flip the next length alone. Even the best possible finite probe protocol needs a justified restriction on the alternatives.

## Exhaustive experiment

There are 729 labeled transition graphs and eight binary lamp masks per graph. Deduplicating the 31-bit response tables yields 1,054 laws. These are two different denominators. The investigator precomputes a question tree over the possible laws without receiving a target index. Its only case-specific input is the response callback. The hypothesis class includes the generating law by construction.

| Questions | 8 | 9 | 10 | 11 |
| --- | ---: | ---: | ---: | ---: |
| First forced grouping | 108 | 412 | 490 | 44 |
| First unique law | 0 | 48 | 850 | 156 |

On 534 laws the two events coincide. On 356, 156 and 8 laws the grouping leads by one, two and three questions respectively. The state budget, counting measure and policy matter. These are exhaustive grid counts, with no frequency inference about real systems.

The predictor is frozen in memory before the scorer reads target answers. The second lab interchanges a and b. The scorer uses every word of lengths five through seven, 224 per labeled machine. The supplied mapping tests a known change of coordinates. These withheld answers are logically implied by the bounded source, so transfer here tests internal consistency under re-encoding. No unknown mapping or genuinely new dynamics were learned.

| Condition | Errors / 1,306,368 | Machines with errors / 5,832 |
| --- | ---: | ---: |
| Supplied swap | 0 | 0 |
| Ignore the swap | 364,032 | 3,128 |
| Supplied swap, hidden world flips at length five only | 186,624 | 5,832 |

The delayed alternative agrees on every permitted question and inverts all 32 length-five answers. It defeats every frozen predictor in this grid. A successful replay cannot establish the size bound in nature.

## The missing fourth state

We stipulate a separate objection lamp. Every possible objection mask on the same graph is queried independently with the same tree. Grouping by both residuals preserves the answers to all protected questions. A task-only grouping loses information exactly when some histories in the same task class have different objection futures. A bad decoder alone would not establish this loss.

- In **2,056 / 5,832** machines the immediate task bit merges distinct task futures.
- In **10,784 / 46,656** task–objection combinations a task-only grouping loses a protected distinction.
- **Zero** combinations show both. This is forced by the design. Two states with the same present output and different futures require a third state with a different output. These three futures are pairwise distinct. Losing an objection requires another state sharing a task future.

The follow-up four-state witness is a deduction after observing the zero. It was outside the registered grid. Reset and Copy behave identically for the task. Only Copy has an objection. Reset and Wait are both dark, yet a lights the lamp only from Wait. All states are reachable.

| State | a | b | Task | Objection |
| --- | --- | --- | ---: | ---: |
| Reset | Wait | Copy | 0 | 0 |
| Wait | Flash | Flash | 0 | 0 |
| Flash | Copy | Copy | 1 | 0 |
| Copy | Wait | Copy | 0 | 1 |

The lower bound and witness in [Limits.lean](Limits.lean) establish a sharp minimum for this shared-state model. A different model with external memory changes the question. Preserving an answer channel does not ensure standing, permission to object, effective remedies or authority to change the objective.

## Retroactive review

CLEAR v1.0, in a user-supplied advisory response to [PARALLAX V](https://github.com/DeepNeuron/open-recursion/pull/349), motivated the distinction between retrospective checks and recognizable audits. CLEAR had no scoring, approval or veto role. No live CLEAR recommendations were sampled.

The [archive at commit 5346932](https://github.com/DeepNeuron/open-recursion/blob/534693223ab22371f91c3a19efbbdfb12a349784/research/parallax/emergence/decisions.txt) has SHA-256 `1d669cdce5b7e5f7d82ebb4ba04cbf11f83315a0eba0215d37c0c2fb905f90d2`. Every line is eligible, one per distinct law in ascending order. Each line contains the table in hexadecimal, first forced depth, probe indices in two-digit hex, the frozen quotient edges in state order (a then b), and decimal output mask. Index i denotes the binary digits of i+1 after the leading one with 0=a and 1=b. Table bit i gives the answer. State zero is initial. The first field is a retrospective key, never a query input.

A separate reviewer can pin that commit, independently enumerate the eligible population, record a sampling plan and draw after fixation. Include failures, preserve the original ordering and do not substitute cases. For each selected path, reconstruct the surviving laws at each prefix, verify the split and first unanimity, then check the frozen predictor against each compatible generator. Publish discrepancies and inclusion probabilities. The entire synthetic population is small enough to replay. The archive pins deterministic reconstructions, with no independent timestamp per query or blinding of this study's author.

For ordinary evaluator calibration, the eligible population would instead need contemporaneous ordinary decisions fixed before selection, an independently checked coverage record, protected access and an external standard of correctness. Sampling fixes selection only under the stated design. It cannot recover missing cases, rule out anticipation or identify sponsor effects without comparable cases. Self-assessment supplies no ground truth.

## Replay

Run from the repository root with Python 3.12 and Lean 4.19.0.

```sh
bash research/parallax/emergence/check.sh
python -m pytest tests/test_parallax_emergence.py -q
```

[Python](experiment.py) constructs the query tree. [Replay.lean](Replay.lean) instead enumerates the five partitions of three states and selects the coarsest transition congruence respecting the outputs, then restricts to reachable histories. The script compares all 5,832 rows including all eight joint partitions per row. [audit.py](audit.py) separately walks literal strings and checks the logged questions, first agreement and transfers. [Axioms.lean](Axioms.lean) reports dependencies. The proofs cover abstract claims. The executable comparisons are computations, with no verified compiler-to-experiment correspondence.

**Same-model evidence pending independent reproduction.** No live model, training, self-modification, empirical agency claim or governance authorization.
