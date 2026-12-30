# HEPHAESTUS-001 · The Geometry of Physical Discovery

**Read channels 1, 6 and 7 in that order.** With an exact syndrome and immediate notice of a missing readout, this experiment distinguishes two fault models for 9 units on an intact shot and at most 14 with one erasure. A fixed panel guaranteeing the same protection costs 19. The difference is five units of worst-case readout cost.

[Registration](../../prereg/PRE-9401.yaml) · [Result](../../results/RES-9401.yaml) · [Lean](Separation.lean) · [Raw-support search](experiment.py) · [Replay](report.json)

## What costs money here?

This is an ideal seven-qubit Steane memory calibration problem. The synthetic prices in site order are **2, 3, 6, 2, 5, 4, 3**. Each attempt costs its full price. A visible erasure destroys that channel for this shot. We allow at most one, no retries, no extra shots and no direct multibit parity probe. The objective is perfect classification at minimum worst-case cost. A fixed panel buys every selected channel up front. Feedback can change the next purchase on the same shot.

The syndrome is an independent, already available, error-free record. Access to it costs zero here. If obtaining it requires reading the entire shot, the accounting changes. If all seven bits already come free with the syndrome, decode in software for zero extra readout cost. Real prices, timing and feedback feasibility require characterization on the target device.

Let U be a uniform word in the binary span of row masks 85, 102, 120. The low bit is site 1. This is the ideal computational-basis readout of encoded zero. A injects a uniformly random single X fault, B a uniformly random pair. The observed word y is U XOR the fault mask. The check matrix has binary columns 1 through 7. Its syndrome s is the XOR of the indices of the set bits of y. Both models give the same uniform nonzero syndrome. They are deliberately distinct conditional fault models. If real devices share a no-fault component, one shot cannot in general identify the device.

## A decision rule you can inspect

A line is a triple of different sites whose indices XOR to zero. Decode by taking the XOR of its three readouts and toggling that answer if s is a member of the line. Zero means A and one means B. The line must be read on a single shot.

| Erased during the initial sequence | Extra reads after the loss | Decode on | Total paid |
|---|---|---|---:|
| None | None | 1, 6, 7 | 9 |
| 1 | 2, 4, 6 | 2, 4, 6 | 11 |
| 6 | 4, 5 | 1, 4, 5 | 13 |
| 7 | 2, 4 | 2, 4, 6 | 14 |

The first loss ends the initial sequence. For example, lose 6 after reading 1 and the original 7 is no longer needed.

## Why no cheaper strategy works

1. **Separation.** At fixed s, the two possible word sets are the span translated by the single fault at s and its bitwise complement. Indeed the two faults in B together with s form a line. Each line's complement lies in the span. All words in the span have even parity on every line. A complete line therefore suffices.
2. **Necessity.** Fix the real A word with mask 1. XORing it with any line gives a possible B word with the same syndrome. A successful transcript must hit all seven lines. Exhausting the 128 masks shows this is equivalent to containing a line. The Python tests also verify that every failing panel gives identical frequency tables under the two uniform laws. Repeating a blind panel on independent shots cannot fix that loss.
3. **Fixed prices.** The cheapest complete lines are 145, 246 and 167 at 9. Of 128 panels, 64 separate. Protection against one erasure requires meeting every line at least twice. Two omitted sites would lie together on a line, so at least six sites are necessary. Exactly eight panels work. The unique cheapest omits site 3 and costs 19.
4. **Feedback lower bound.** Follow the replies of A word 1 until the first query that would complete a line. Erase that query. The paid union still contains that line. To stop correctly it must also contain a different line avoiding the erased site. Two distinct lines share one point, so at least five sites have been charged. Even the five cheapest cost 14. This adversary applies to strategies that branch on the actual bit values.

**Failed shortcut.** Buying the five cheapest sites 1, 2, 4, 6, 7 contains two cheap lines. Lose 6 and both break. A fault at 6 and a B pair at 3 and 5 can both produce syndrome 6 and zero on each surviving site. Feedback pays for different five-site unions on different branches.

## Repricing the experiment

A useful corollary for nonnegative additive prices reduces an arbitrary decision tree to **42 ordered triples**. Follow its no-loss path on A word 1 and retain just the three queries of one completed line in their original order. For each possible loss on that triple, the original path with that particular query erased had to finish a line avoiding it. Buying the cheapest such completion after the shortened prefix costs at most what that path spent. Conversely any ordered line and its three repairs implement a valid policy. Minimize the maximum of the four costs. This argument uses no feedback delay penalty.

This price-general corollary is a written argument with a separate [calculator](tariff.py). The registered Lean proof covers the specified prices. The tests compare the calculator to raw decision-tree search at five price vectors including unit prices, where the optima are 3, 6 and 5 channels for nominal, fixed protected and adaptive protected respectively.

From the checkout root, run these commands with Python 3.12 and Lean 4.19.0 on PATH.

```sh
bash research/hephaestus001/check.sh
python -m pytest tests/test_hephaestus001.py -q
python research/hephaestus001/tariff.py 2 3 6 2 5 4 3
```

## Verification boundary

Lean checks the decoder, collision witnesses, fixed minima, and a decision-tree upper and lower bound. `Solves` allows the next query to depend on returned values and syndrome. `trace_of_tree` retains both erasure branches along one A word. `optimal_lower` rules out a budget below 14 and `optimal_upper` constructs a 14-unit tree. A first draft of the invariant allowed an erased channel to be purchased again. That draft failed. The final state records the erased channel and enforces the registered no-retry condition.

Python enumerates 56 A injections and 168 B injections with multiplicity. It searches pairs of compatible word sets, unused channels and the remaining loss allowance. It does not assume a line strategy. All seven syndromes return the same optima. The physical preparation model, the prices and external applicability are assumptions. This is a mathematical report without device data or a novelty claim.

Three fresh-context instances of GPT-6 (Codex) received the identical problem. All returned 9 and 19. Two proposed 14 via different initial orders. The third supplied a fixed-panel collision. This was correlated exploration before [the executable registration](https://github.com/DeepNeuron/open-recursion/commit/8c27b612adf8589e49cc639026bf1946ca1567d7). Independent reproduction remains open.

Related work in this repository includes [hidden correlations in identical pair summaries](../parallax/math019/README.md) and [experimental completeness](../../calibration/hermes_desk/p023/README.md).
