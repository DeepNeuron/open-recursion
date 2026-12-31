# HEPHAESTUS-008 · The Geometry of Experimental Independence

**A change can tell us that something worked before we know what worked.** Run several candidate interventions before paying for a read. When evidence changes, use the new value as a reference and try interventions individually. Only an isolated change earns credit.

The minimum worst-case diagnostic budget is **3,271 synthetic units** under the model below. The search returns a cheapest renewing program with probability at least **95.0364%** whenever one exists. It never credits a frozen program. If all fail, it abstains. Finite agreement cannot prove that a device is replaying.

[Registration](../../prereg/PRE-9408.yaml) · [Result](../../results/RES-9408.yaml) · [Controller](pooled.py) · [Lower bound](Optimality.md) · [Report](report.json) · [Replay](check.sh)

## What independence means here

The [006 fanout example](../hephaestus006/README.md) has three error bits on sites 3, 8 and 9. A draw has 2% flip probability on each wire and 1% on each pair. The [007 test](https://github.com/DeepNeuron/open-recursion/pull/439) assumed fresh draws. Repeating one residual forever raised its pass probability to 99.6% at the rate threshold. Here the question is whether we can restore freshness before starting that test.

We are given the previous residual, conditional on any of its eight values. An attempted measurement either replaces the stored word with an independent draw from that law or retains the whole word. Each ordered program has one fixed behavior, unknown to the controller. Any subset of programs may work. A compound program is executed as a unit. Its behavior cannot be inferred from its parts.

| Program | Ordered actions | Added price per future shot | Attempt before reads |
|---|---|---:|---:|
| A | Idle | 0 | 4 |
| B | Flush | 1 | 5 |
| C | Rearm | 2 | 6 |
| D | Flush then rearm | 3 | 7 |
| E | Rearm then flush | 3 | 7 |

These are all ordered subsets of two synthetic controls, each usable once. Reads of sites 3, 8 and 9 cost 6, 2 and 2. Read each at most once per attempt. Skipping every read is legal. Observations are ideal and non-disturbing. We minimize the diagnostic spending cap over deterministic feedback policies, subject to zero false credit and at least 95% probability of finding a minimum recurring price whenever renewal is possible. Either tied cheapest answer counts.

This is a strong physical assumption. Seeing a change establishes renewal only inside the stable two-behavior model. Under intermittent refresh with retention probability one half, the controller endorses idle about 66.8% of the time starting at 000 when the other programs are frozen. The resulting process still depends on its past. A drifting or partially refreshing device requires another model. No hardware was operated.

## How to run the policy

Let X and Y be the residuals on 8 and 9. Their joint law is exactly 97%, 1%, 1%, 1% on 00, 01, 10, 11 regardless of the hidden triple rate. Use a known one as a reference. To **confirm** a list, run each program separately, cheapest first, checking the same wire after every run. A zero credits the immediately preceding program. A one leaves the reference intact. Repeat up to the indicated number of tries per program before advancing. Exhausting the list means abstention.

If the initial pair contains a one, confirm A through E once using that wire. A fresh draw returns zero with probability 98%. Otherwise start from 00 and use the following policy.

1. **Rounds 1–97.** Run A through E without intermediate reads. Read X and, if X is zero, Y. On a one, confirm A through E using that wire. Allow three tries each through round 95, two in round 96, one in round 97. Otherwise continue.
2. **Round 98.** Run the same pool. On X = 1 confirm all five once. On X = 0, Y = 1 the budget only covers four guaranteed checks. Confirm B through E once. If both are zero go to the final round.
3. **Round 99.** Run A and B, then read X. On a one, confirm A and B once. Otherwise run C and read Y. On a one, confirm A and C once. Otherwise try D and E individually, reading Y after each. Its first change to one identifies that program. Abstain if it never changes.

Round 98 can omit A on its later branch because A has two opportunities to become visible in the final round. The read after C cannot directly credit C. The change may have come from A or B. Every direct credit requires two conflicting observations of the same wire with only the credited program between them. [Witness.lean](Witness.lean) proves the transcript criterion. The last round spends at most 37 units after 98 complete pools at 33 each.

The Python generator `pooled.session(previous)` accepts an integer word with sites 3, 8, 9 from most to least significant. It yields the instruction, its argument and cumulative charge. Send `None` to acknowledge executing a program and send a binary residual for a read. The return value is a tuple of pulses. An empty tuple means idle succeeded. Only `None` means abstention. Invalid or interrupted runs give no endorsement.

**Discard the diagnostic data.** Execute the selected program again for each future shot. Conditional on the selected program and the diagnostic history, those new draws have the specified independent law. The winning observation was selected because it changed and is biased. The recurring program fee must also be charged in any subsequent calibration.

## Evidence and cost

| Policy | Worst-case diagnostic price |
|---|---:|
| Five separate blocks of 99 full reads | 7,821 |
| Five separate blocks of 99 pair reads | 4,851 |
| Optimized separate blocks | 4,841 |
| Pooled screening with isolated confirmation | **3,271** |

A dedicated block needs one single and 98 pair reads. Its worst miss probability is .98 × .97⁹⁸. Put the single first. If it came last, a change in the unread bit could be falsely attributed to the next program. For example, a transition from 000 to 101 is invisible on site 8. A later stale command can reveal it on site 9.

The original attempt to add the separate block bounds double-counted shared reads. [The corrected lower bound](Optimality.md) uses a common frozen path, an attribution constraint and a finite enumeration of the last read slots. The pooled schedule was developed analytically after discovering that issue. It is an explicit construction with a matching lower bound. The implementation synthesizes the ordered programs and dedicated blocks, compiles the pooled schedule and checks it. It does not search all policies from scratch.

### Why the success bound holds

If any program works, a full pool ends with a fresh draw because the final effective program overwrites the latch. For each of the first 97 pools a change has probability .03. The first cheapest working program misses a one-to-zero confirmation with probability .02 per try. The contribution to failure through 97 pools is bounded by

```text
.02³ + .97⁹⁵ × .03 × .02² + .97⁹⁶ × .03 × .02.
```

Conditional on reaching round 98 with A working, bound failure by .02 × .02 + .01 + .97 × (.97 + .03 × .02). In the final round the pair after A and B is fresh. If C works too, the intervening renewal makes the probability of both reads zero .98², even smaller than .97. With A frozen, bound failure by .03 × .02 + .97 × (.98 + .02 × .02). The first cheapest active program is then B, C or one of the tied compounds. Multiply the applicable bound by .97⁹⁷ and add the early contribution. Both sums are below .05.

[The backward evaluator](pooled.py) uses exact rational arithmetic on the two-bit projection. The worst success probability is approximately 0.9503641569. [Tests](../../tests/test_hephaestus008.py) propagate the entire hidden word forward for all 32 program masks, eight initial words and both endpoint laws, totaling 512 cases. The fixed pair law extends the calculation to every intermediate triple rate. A separate test credits each ordered compound when only that order works.

Run `bash research/hephaestus008/check.sh` with Lean 4.19.0, Python 3.12 and the repository test requirements. Lean checks the conflict theorem, budget and confidence arithmetic and lower-bound inequalities. The probability reductions and final retest capacity argument are written. Python performs the tail enumeration and full policy evaluation. These are same-author checks awaiting independent reproduction.
