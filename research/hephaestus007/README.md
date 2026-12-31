# HEPHAESTUS-007 · The Geometry of Experimental Certification

**Pay for the expensive control read only when the cheap outputs make it useful.** Under the calibration assumptions below, this cuts the minimum worst-case budget to **8,144 synthetic units**. Testing for triple flips directly costs 41,930. The price is a cap on a run, including the unlucky paths.

[Registration](../../prereg/PRE-9407.yaml) · [Result](../../results/RES-9407.yaml) · [Experiment and controller](certify.py) · [Policy table](report.json) · [Replay](check.sh)

## What a pass means

The [006 pairwise menu](../hephaestus006/menus.json) has one unresolved fanout, site 3 controlling 8 and 9. Let t be its probability of flipping **all three** outputs together. The strict 006 verdict stays **undetermined** after a finite clean run. A positive but arbitrarily small t can still generate the same finite all-zero history.

We instead test a declared rate target. Withhold on evidence of a fault. Otherwise issue a rate pass at the end of the policy. Require both

- probability one of passing when t = 0, and
- probability at most 5% of passing for **every t ≥ 0.1%** consistent with the margins.

These are repeated-experiment guarantees. A pass supplies no posterior probability that this particular gate is safe. There is no power guarantee for 0 < t < 0.1%. A withheld pass does not establish that t reached 0.1%. No QPU was used.

## The physical protocol and its assumptions

Apply the same operation to a known 100 input in wire order (3,8,9). Ideal output is 111. Each residual is the observed bit XOR its expected value. A reader can return one output without disturbing the others. Fresh shots have independent identically distributed residuals. Within a shot we allow dependence. Each bit has exact flip probability 2% and each pair has exact joint flip probability 1%. As in 006, the fault law is assumed to transfer across the relevant operation contexts.

The control input is supplied. Each shot costs two to prepare the helpers and two to apply the gate. Reads 8 and 9 cost two each, and read 3 costs six. Reference preparation and readout are exact. Buy each bit at most once, in any order, and adapt to all observations. Discard the shot before starting another. No additional operations, pooled shots or parking partially measured shots. Feedback and classical processing cost zero.

| Procedure | Full shots required | Hard budget |
|---|---:|---:|
| Look only for triple flips | 2,995 | 41,930 |
| Always read all outputs, test odd parity | 748 | 10,472 |
| Adaptive parity test | Variable, including partial shots | **8,144** |

The first two rows are fixed full-panel baselines. Adaptation saves 22.23% versus the best full-panel statistic and 80.58% versus watching only triples in full panels.

## Discovering the alarm

The [006 joint-law constraints](../hephaestus006/Evidence.lean) force the following distribution.

| Residual | 000 | Each of 011, 101, 110 | Each of 001, 010, 100 | 111 |
|---|---:|---:|---:|---:|
| Probability | 0.97 − t | 0.01 − t | t | t |

At t = 0 every even residual has positive probability. Every observation of one or two bits can be completed to an even word. Consequently any finite transcript without a fully observed odd word is possible under the zero-rate law. Withholding there violates certain acceptance. Conversely we can always withhold immediately on a completed odd word. This derives the strongest admissible alarm. Its probability is **4t**. It relies on exact margins, including for the inference from a singleton flip.

At the boundary t = 0.001, the minimum full-shot counts follow from 0.999ⁿ ≤ 0.05 for triples and 0.996ⁿ ≤ 0.05 for odd parity. After two reads the conditional probability of odd parity is 1/970 for 00 and 1/10 for every other pair. That 97-fold difference pays for feedback.

## What the optimal controller does

Start with 8,144 units. While at least 50 remain at the start of a shot, buy reads 8 and 9. If both residuals are zero, discard the shot for a total cost of eight. Otherwise buy read 3 for a total of fourteen and withhold immediately on odd parity. Near the budget limit, the discrete prices matter.

| Remaining even units before the next shot | Action |
|---|---|
| 0–12 | Stop and issue the rate pass |
| 14–18 | Buy all three and test parity |
| 20, 26, 34, 40 or 48 | Read 8. Discard on zero, otherwise finish and test parity |
| All other even amounts ≥ 22 | Use the two-cheap-read rule above |

The generator `session()` in [certify.py](certify.py) yields the shot number, requested site and units remaining after purchase. Start a fresh gate application whenever the shot number increases. Send back the requested **residual** bit. Only normal termination with `rate_pass` counts as a pass. Missing data, interruption or a violated assumption invalidate the run. The generator does not operate hardware.

## Why cheaper policies fail

Measure budget in two-unit ticks. Let V(b) be the minimum pass probability at t = 0.001. For b < 7 no complete word is possible, so V(b) = 1. Surplus budget can be ignored. By exchangeability any read order can be simulated by buying the cheapest available wire first and relabeling observations within that shot. Every prefix then costs weakly less. The complete shot still costs seven ticks.

For b ≥ 7 set A = V(b−3), B = V(b−4), C = V(b−7). The first read can be followed by a discard, or a second read and a separate choice for each result. In masses per thousand the optimal contribution from a prefix with first bit zero uses m = 970, and first bit one uses m = 10.

```text
F(m) = min((m+10) A, min(m B, (m−1) C) + min(10 B, 9 C))
V(b) = (F(970) + F(10)) / 1000
```

Completing a pair removes exactly one unit of odd mass at the boundary. The prefix masses are constant throughout the family. Completed even masses decrease with t, and odd branches stop. Induction on remaining budget therefore makes t = 0.001 the worst allowed alternative for this policy. Fresh shots are independent, so past history cannot improve on the optimal continuation at that budget. Randomized policies average deterministic choices. Reading nothing cannot improve on retaining the unspent budget.

| Available price | Minimum probability of passing at t = 0.001 |
|---|---:|
| 8,142 or 8,143 | 5.0019581% |
| 8,144 | 4.9982772% |

All prices are even. The optimizer uses exact integers scaled by 1000 to the power floor(b/3). The [independent test implementation](../../tests/test_hephaestus007.py) generates all 243 first-shot trees, including expensive-first choices, and checks outward-rounded bounds at every budget. There are three choices of first wire and nine continuations after either first bit. A continuation either discards or chooses one of two wires and one of four purchase rules for the last bit.

## Failure controls and proof scope

- **Dependence across shots.** Repeat one draw forever, keeping every single-shot marginal and t = 0.001. The frozen policy passes 99.6% of runs.
- **Marginal drift.** Draw 000 with probability 0.999 and 111 with probability 0.001 independently. The same triple rate now yields a 36.11% pass probability. A run cannot validate its own sampling assumptions.
- **Strict support.** Even for the exact margins, all-zero residuals have positive probability in both worlds. Keep the 006 hard-support decision separate. A practical deployment also needs independently justified calibration margins, reliable references and a reason to trust shot independence.

Run `bash research/hephaestus007/check.sh` with Lean 4.19.0, Python 3.12 and the repository test requirements. [Signal.lean](Signal.lean) proves the forced masses, optimal full-word alarm and completion properties. [Boundary.lean](Boundary.lean) proves the local minimum, monotonicity in continuation costs and homogeneity. Lean kernel evaluation checks the fixed thresholds and the adjacent adaptive budgets. The rolling recurrence rounds down and up separately at scale 10¹². Positivity and monotonicity preserve these bounds at each step. Each digit fits in base 10¹³ because the minimum never exceeds the discard option. The transcript reduction, statistical interpretation and induction connecting the rounded computation to real risks are written arguments. This is a same-author check awaiting independent reproduction.
