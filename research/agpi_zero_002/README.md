# AGPI-Zero 002 · The emergence of epistemic agency

**Can a proposed correction destroy a truth even if it preserves every previously satisfied algebraic check?** Yes. In seed 0 after 24 labeled columns, changing one decision made 246 additional equations hold. It broke 13 sums, including 1 + 5. That is a failure of internal consistency as a criterion for correction.

[Open the local explorer](explorer.html) after downloading it. Switch between the original decisions, the consistency proposal and four edits guided by truthful feedback. [Registration](https://github.com/DeepNeuron/open-recursion/commit/f119b4f25d014c84f129c8c4ff141b5b788bf146) · [Design](../../prereg/PRE-8452.yaml) · [Result](../../results/RES-8452.yaml) · [Lean](Agency.lean) · [All outcomes](report.json)

## What made the decisions?

A small Transformer supplied each frozen prediction table in a previous study. **We supplied the diagnostic policies.** They inspect copies of those tables and propose alternative answers offline. The original network never chooses a check, requests evidence or updates its weights. Whether it could learn to do so remains open.

This track concerns the local rules of binary addition. The separate [AGPI-002](../agpi002/README.md) physics study is unchanged. This contribution uses Open Recursion's [public instruments](../../docs/public-instruments/README.md) for typed synthetic observations and comparisons. It adds no private laboratory code, training, authorization or deployment.

## Measurement

A key consists of three bits from the previous column (the inputs and predicted output), then two current inputs. Start with history 000. Process low bits first, feeding predictions back. For each ordered pair of three-bit integers the fourth column has inputs 00. Compare all four result bits to the integer sum. An exact table matches all 32 local decisions.

The earlier AGPI-Zero 001 experiment exported 152 greedy tables from 14,712-parameter Transformers trained from scratch on five-bit windows. The CSV contains only run coordinates and exported decisions in ascending binary key order. There are 112 designed sequence prefixes, 25 ordinary random sums, 10 randomly masked subsets and five shuffled-label controls. Seeds, training sizes and repeated tables overlap. There are 107 distinct tables. The 34 exact runs all yield the same table.

These historical inputs and the previous exactness counts were known when designing this study. PRE-8452 fixes the new analysis before execution. The replay starts at the exported tables. It does not reproduce neural training or check floating-point extraction. The archive is a finite case study with controls, unsuitable for estimating population rates.

### Can consistency identify the mistake?

Let f be the low three output bits, interpreted modulo eight. Check commutativity on 64 ordered pairs and associativity on 512 ordered triples. Each equation counts once, including repeated operands. These equations are supplied priors. Neither proposal uses the target answers. We evaluate all 32 possible single-key changes and keep the strict improvement with the fewest failed equations, breaking ties by the lowest key. The protected variant additionally rejects any loss of a previously passed equation. Both abstain if no candidate qualifies.

| On 118 originally faulty runs | More correct sums | Lost at least one correct sum | Abstained | Became exact |
|---|---:|---:|---:|---:|
| One consistency edit | 90 | 19 | 2 | 25 |
| Preserve passed equations | 39 | 12 | 59 | 25 |

The columns measure different outcomes and overlap. For example, full repairs count among improvements. The first arm also broke one previously correct local decision on 20 runs, and the second did so on 14. Some local truths had never appeared on a fully correct path. Among all 4,864 possible single-key flips, 481 improved the number of correct sums and 3,728 broke at least one. The no-edit baseline retains the 34 exact runs and repairs none. Both policies abstained on those 34.

For the opening example, the number of passed checks rose from 30 to 276 out of 576. Correct sums fell from 22 to 9 out of 64. All nine were correct before. Even a table that always emits zero passes all 576 equations and answers only 0 + 0 correctly. The internal tests admit other operations. Nine of the twelve protected regressions came from the designed prefixes, two from random sums and one from a shuffled control.

### What evidence makes a correction safe?

A separate diagnostic starts from each original table. Choose the three-bit input pair whose current path covers the most distinct unverified keys. Break ties lexicographically. Starting with the lowest bit, ask whether the predicted prefix through that bit agrees with the true sum. Stop at the first rejection. Earlier bits agree, so both paths reached the same local decision. Its value is binary. Rejection determines the other bit exactly. Mark the agreed and corrected keys, then choose a new probe. The simulator discards its temporary state after scoring.

This **is supervision**. The verifier never sends a key or a target bit, but its reply determines the correct bit at the first disagreement. A direct 32-key oracle would be cheaper if local labels were available. The multi-round arm has more evidence and compute than the one-edit arms. It is a sufficiency test, not a fair contest of model quality.

* All 118 faulty runs reached the exact table. The 34 correct controls stayed exact. The 152 runs used 758 edits across 2,827 rounds with zero local or whole-sum losses at any step. Calls per run ranged from 62 to 73, median 68. The maximum was 18 edits.
* Counting each distinct table once gives 107 exact endpoints with 730 edits. The two internal policies increased the number of correct sums in 79 and 29 distinct tables. They lost at least one correct sum in 19 and 12, respectively.
* Invert only the first answer to an exact table. The resulting first edit at key 1 breaks 22 of 64 sums. This control scores immediate harm before any later recovery. The type checker cannot establish the truth of an observation.

### What Lean proves

[Canary.lean](Canary.lean) supplies the addition invariant from the earlier canary experiment. [Agency.lean](Agency.lean) proves that a truthful first rejection corrects a wrong key and leaves every already correct key unchanged. Every previously exact whole sum at **any width** survives the edit. The theorem applies after each valid edit. If any binary target is possible, a revision universally safe for every target must preserve all decisions. The kernel also verifies the protected counterexample, the two equation counts and the loss of precisely 13 sums.

The finite replay checks probe selection, coverage, endpoints and call budgets. Lean does not certify the Python implementation, the aggregate counts, honest feedback or autonomous discovery. The separate replay is by the same author. External reproduction is pending.

## Reproduce

From repository root with Python 3.12 and Lean 4.19.0 on PATH, run

```sh
bash research/agpi_zero_002/check.sh
python -m pytest tests/test_agpi_zero_002.py docs/public-instruments -q
```

The shell script compares a fresh report byte for byte, replays it in a second implementation and checks the proofs. The second implementation uses printed binary windows, equation masks, and the least differing bit of whole integers. It imports neither the primary scorer nor the proposer. Tests include all 32 single-error controls, missing and conflicting verdicts, a constant operation and the observed regression.

### Reading the data

[report.json](report.json) maps each seed/condition/column count to a decision string under runs. Records are keyed by that string to preserve multiplicity without duplicating traces. The initial triple gives correct sums, failed equations and wrong keys. Each delta lists sums gained, sums lost, local truths gained and local truths lost. The toggles array gives a delta for each key. Raw and protected proposals record key (null for abstention), failed equations after, formerly passed equations lost and delta. Each prefix step records operands, number of replies, changed key (null if none) and delta. The named summaries include all fits, originally incorrect fits and unique tables. The attack on the first reply records operands, key and delta. The constant control records failed equations and correct sums.
