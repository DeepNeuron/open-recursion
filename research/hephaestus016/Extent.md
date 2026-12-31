# How much future standing can we infer?

Exploratory follow-up to [HEPHAESTUS-016](README.md) · [Lean](Extent.lean) · [Result](../../results/RES-9516.yaml) · [Replay](extent.sh)

The trade that motivated the experiment is unresolved with one possible reporting error and seven permitted role changes. The earlier self gains 3, the later self loses 7, and the model still allows both verdicts. Is it consistent with this evidence to take **every** present gain?

**No. Every compatible rule declines at least 13 of the 64 trades. Only six declines are common to all rules.**

The first number measures the least protection any complete policy must provide. The second counts decisions the evidence settles individually. The remaining protection has to exist somewhere, even though we cannot identify where.

## Why 13 is sharp

Every retrospective rule fitting at least six of the seven answers must decline at least 20 trades. Deleting one positive answer from the three required declines removes at most four cells from their original 24-cell upward closure. A negative answer cannot reduce that lower bound. Even if all seven changes favor the present self, at least 13 declines remain.

Here is an attaining pair. Each row gives the largest gain declined at each loss, with zero meaning take at every gain.

| Loss | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Retrospective | 0 | 0 | 2 | 2 | 2 | 2 | 6 | 6 |
| Prospective | 0 | 0 | 0 | 0 | 1 | 2 | 4 | 6 |

The retrospective rule misses only (4,5). The row sums are 20 and 13. The second row lies everywhere at or below the first, so their disagreement count is exactly seven.

## Which six?

The common declines are (1,6), (1,7), (1,8), (2,7), (2,8) and (3,8). For every other trade there is a compatible rule that takes it. These need not be the same rule. Calling only those six trades protected and taking the remaining 58 would violate the evidence and the declared limit.

Lean verifies the universal lower bound, the attaining pair and the exact intersection. A separate direct enumeration finds 864 compatible retrospective rules and 10,801 compatible prospective rules. The counts concern a synthetic grid with equal cell weights. They do not imply a moral quota or a probability of any rule.

Run `bash research/hephaestus016/extent.sh` from the repository root.
