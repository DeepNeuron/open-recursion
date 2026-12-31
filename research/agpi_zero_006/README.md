# AGPI-Zero 006 · The Geometry of Remembering Why

Can a past mistake prevent a similar mistake on an unfamiliar task? **Yes in this symbolic setting.** A failed decision and a successful replay led to a rule that prevented 1,769 mistakes across three synthetic domains. Giving a planner the same calibration tables also let it outperform the rule without any history. The experiment separates transfer from necessity.

[Hypothesis](../../hypotheses/H-8460.yaml) · [Preregistration](../../prereg/PRE-8460.yaml) · [Result and hashes](../../results/RES-8460.yaml) · [Full counts](report.json)

## The mistake

The [005 case](https://github.com/DeepNeuron/open-recursion/blob/190240c5014afce8e34c5544baea87d27308dee1/research/agpi_zero_005/example.jsonl) supplies the observation alone. To keep this PR independent of #424, [experiment.py](experiment.py) transcribes its guesses 0000 and replies 111010, then recomputes all possible words under two errors. Here the learner must decide the fourth bit from one additional instrument. This is a **new** decision error created by the 006 baseline. The earlier notebook stored evidence.

| Candidate word | Required action | Instrument A | Prediction A | Instrument B | Prediction B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0000 | 0 | 0 | **1** | 0 | 0 |
| 0001 | 1 | 0 | 1 | 1 | 1 |
| 0010 | 0 | 1 | 0 | 0 | 0 |
| 0011 | 1 | 2 | 1 | 2 | 1 |

Both probes distinguish five of six pairs. The original policy chooses A by menu order. The decoder predicts the most common action per reading, with ties going to the larger action code. On 0000 it says 1. B gives the same histogram but groups two cases requiring action 0. It succeeds everywhere.

The history contains the reading-to-action correspondence and whether **any** error occurred for each instrument across the four calibrated worlds. A single observed failure without the alternative replay leaves 14 possible rules. Demonstrating success here requires all four labeled rows. These are synthetic counterfactual replays, not eight independent discoveries.

## What carried across

[transfer.py](transfer.py) tries every boolean function of two comparisons on a pair of distinct rows. Do their readings match? Do their required actions match? A probe is vetoed when any pair satisfies that function. Only mask 4 of the 16 masks fits both outcomes. Its rule is to avoid grouping rows that have the same reading and require different actions.

Prefer an unvetoed instrument, then maximize the number of pairs distinguished, favoring the first candidate in ties. If both are vetoed, keep the original choice. Every run must answer. A new domain supplies candidate rows, required action codes and two calibrated reading columns. No word-to-row mapping, domain name, transfer label or actual test row enters selection. The experimenter supplies the common table format, the comparison language and the ranking policy. The learner infers which relation to veto. It sees enough target calibration information to solve the problem directly.

**Ambiguity.** Let the learner also ask whether the two actions occur equally often. All source actions occur twice. Now 16 of 256 rules fit. One credible rival vetoes a collision only when the actions are equally common. It transfers to the balanced switch task and misses every gain on telescope and cargo. The evidence alone does not choose between these generalizations.

## Exhaustive evaluation

Every set partition of the calibrated rows is a possible instrument, up to renaming its readings. Test every ordered pair of distinct partitions and every true row. A new action uses a new synthetic interpretation. The three tasks share the finite decision-table structure.

| Task | Action rule | Instruments | Ordered menus | Row trials | Errors prevented by history |
| --- | --- | ---: | ---: | ---: | ---: |
| Telescope | Period in 2, 3, 5, 7, 11 divides day 11 | 52 | 2,652 | 13,260 | 304 |
| Cargo | Route weights 1–3, 4–5, 6 to three bays | 203 | 41,006 | 246,036 | 909 |
| Switches | Route adjacent pairs to one of three lines | 203 | 41,006 | 246,036 | 556 |

Under stable calibration, history changed the selected probe on 1,289 menus. Both probes were insufficient on 76,218 menus and all those choices stayed unchanged. Counts below use paired errors relative to the same baseline. New errors are cases the original policy got right.

| Stable calibration | Errors | Prevented | New |
| --- | ---: | ---: | ---: |
| Original ranking | 134,434 | 0 | 0 |
| Outcome and histogram | 134,434 | 0 | 0 |
| Full replay | 132,665 | 1,769 | 0 |
| Swapped success and failure | 148,824 | 3,394 | 17,784 |
| Equal-frequency rival | 133,878 | 556 | 0 |
| Minimum calibration errors | 119,294 | 36,806 | 21,666 |
| Direct comparison, added after replay | 128,546 | 5,888 | 0 |

The histogram arm withholds its veto on conflicts or unseen shapes. Its source labels conflict at the same shape and every target has a new width. Its null result follows by design. This weak control does not exclude stronger summaries. The minimum-error planner minimizes total mistakes, allowing it to harm a previously correct row.

**Post-registration challenge.** [dominance.py](dominance.py) switches only when the other instrument's calibrated mistakes form a strict subset of the original mistakes. This history-free policy fixes more errors without sacrificing a single correct decision. For two fixed decoders, it is optimal subject to that constraint. If neither error set contains the other, switching would lose a correct case. See [separate counts](dominance.json). This additional comparison did not enter the registered decision.

**When calibration changes.** Exchange the first and last actual readings for each probe, leaving the calibration untouched. Replay prevents 1,221 mistakes but introduces 308. A remembered veto now has no guarantee. The full report includes both conditions for all registered arms. These frequencies describe exhaustive artificial menus and say nothing about the prevalence of these problems in deployed instruments.

## Reproduce

With Python 3.12 (standard library), Bash and Lean 4.19.0 on PATH, run from the repository root

```sh
bash research/agpi_zero_006/check.sh
python -m pytest tests/test_agpi_zero_006.py -q
```

- [independent.py](independent.py) checks the two source records and reconstructs every registered target count using set partitions, sets of wrong cases and a separate ranking implementation. [Tests](../../tests/test_agpi_zero_006.py) include all 120 telescope row permutations with renamed labels.
- [Remember.lean](Remember.lean) checks the finite source identification and ambiguity, mask meaning, the general equivalence of no collision and error-free decoding when predictions are represented in each bucket, preservation on stable rows, fallback and a calibration counterexample. The separate dominance theorem covers the post-registration comparison. Implementation behavior and empirical counts are checked in Python.
- Same author for proofs and replays. External reproduction remains open. No neural training, weight changes or claim of autonomous analogy discovery.
