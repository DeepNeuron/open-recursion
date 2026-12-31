# AGPI-Zero 003 · One bad answer

[002](https://github.com/DeepNeuron/open-recursion/pull/395) showed that a single false verdict could destroy correct sums. What if the verdict that checks a correction can itself be wrong?

**One wrong reply anywhere is tolerable.** On this arithmetic diagnostic, 38 yes/no calls suffice when every reply is honest and 41 cover the worst case. Three votes per bit cost 96. The guarantee depends on one global fault budget for the whole conversation.

[Hypothesis](../../hypotheses/H-8454.yaml) · [Preregistration](../../prereg/PRE-8454.yaml) · [Result and hashes](../../results/RES-8454.yaml) · [Offline explorer](explorer.html)

## Why a check helps

Each frozen table predicts a sum bit from five bits of context, the previous pair of input bits, the previous output and the current input pair. The fixed addition 93,378,399 + 840,665,463 visits every one of the 32 keys exactly once along the correct path. The design of this probe already uses arithmetic knowledge.

1. Start at the low bit. Ask whether the sum so far, including the table's guess, is correct. Keep the guess on yes and flip it on no. Stage the result and use it for the next history.
2. After each batch of 8, 7, 6, 5, 4 and 2 bits, ask whether the entire revised prefix is correct. Accept that batch only on yes.
3. On no, discard the batch, restore the last accepted history and prefix, and read from there to the end with one question per bit.

A bad draft requires a wrong reply. Accepting that draft would require a second wrong reply on the check. Conversely, any rejection proves that the single fault has occurred, even if the check itself was false. The remaining questions can therefore be trusted.

**Try the failure case.** Open the downloaded HTML locally, choose the perfect table and flip both replies 37 and 38. The last data reply changes the answer at key 0. The check falsely endorses it. The table now returns 5 for 0 + 0 and loses 23 of 64 correct three-bit sums. A source that repeats the same mistake can violate the assumption.

## Exhaustive replay

The only inputs are the [002 archive](../agpi_zero_002/frozen.csv) and synthetic prefix verdicts generated from the fixed addition. The archive contains 152 previously scored rows, including controls and duplicates, with 107 distinct tables. Each row gets a clean run and one run per possible first inverted reply. Until that reply the transcript follows the clean path, so this includes every possible single fault.

| Policy | Clean calls | Maximum calls | Exact final tables | Runs losing a correct key | Runs losing a correct sum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 32 | 32 | 152 / 5,016 | 4,801 | 4,799 |
| Checked batches | 38 | 41 | 5,928 / 5,928 | 0 | 0 |
| Three votes | 96 | 96 | 14,744 / 14,744 | 0 | 0 |

The checked policy took 38 calls on 152 clean runs, 40 on 456 last-batch faults and 41 on 5,320 other faults. All 4,173 distinct-table cases for this policy finished exactly. No wrong decision was accepted. Losses are checked after every accepted write against the immediately preceding state on all 32 keys and all 64 ordered three-bit sums. Scratch drafts stay private to the calculation. The different transcript lengths give different denominators. These counts carry no sampling or population interpretation.

## Where the minimum holds

Fix an ordered partition of 32 into positive batch sizes, one check after each batch, and full rereading from the start of the first rejected batch through the end, without further checks. With m batches, a clean run costs 32 + m. Rejection at batch j (counting from 1) costs 32 + j + bⱼ because j checks and bⱼ repeated bits are paid for. A false check can force any such rejection.

With r extra calls available in the worst case, each bⱼ is at most r − j. Eight extra calls cover at most 7 + 6 + … + 1 = 28 bits. Nine extra calls with five batches cover at most 8 + 7 + 6 + 5 + 4 = 30. Our six batches fit all 32. This proves the minimum worst case of 41, then the minimum clean cost of 38 among worst-case minimizers **in this family**. Other recovery rules or question types may be cheaper. We count replies only, excluding the cost of sending prefixes and computing verdicts.

## Reproduce

From the repository root with Python 3.12 (standard library), Bash and Lean 4.19.0 on PATH, run

```sh
bash research/agpi_zero_003/check.sh
```

- [protocol.py](protocol.py) receives the frozen table and a Boolean callback. [measure.py](measure.py) supplies verdicts, scores each accepted write and searches the partitions by dynamic programming.
- [report.json](report.json) stores records by table string and policy. Index 0 is clean. Other indices give the one-based inverted reply. Each array contains the exact endpoint flag, wrong accepted decision count, any key loss flag, any sum loss flag, calls and rejected batch (zero if none). The separate two-fault control uses the same format.
- [independent.py](independent.py) uses a second representation of the arithmetic and transcript to cross-check every record, both summaries, the bound and the negative control. Both implementations have the same author. External reproduction is pending.
- [Feedback.lean](Feedback.lean) proves delivery for arbitrary predictions under the one-fault budget and exhibits a two-fault failure. [Transfer.lean](Transfer.lean) connects that result to the 002 arithmetic proof. For any binary starting table, every prefix of the accepted writes preserves each initially correct key and sum at any operand width. The completed table adds correctly at every width. [Cost.lean](Cost.lean) proves the partition bound and its attainment.

Lean checks the abstract protocol and arithmetic. The Python and browser implementations are tested separately. Feedback supplies explicit supervision, and the diagnostic can succeed even from a constant table. These results establish a property of an external correction procedure on copies. They give no evidence that a network learned to detect errors, modify its weights or discover arithmetic unaided.
