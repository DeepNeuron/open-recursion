# HEPHAESTUS-016 · The Geometry of Future Standing

**Can an intelligence discover a reason to protect its future self when all its immediate desires favor taking a benefit?**

A lab can infer what it would have to change about its own judgments to justify taking. If those changes exceed a stated limit, the lab must decline to remain consistent with that limit. Without any limit, identical past judgments allow either choice.

[Hypothesis](../../hypotheses/H-9416.yaml) · [Registration](../../prereg/PRE-9416.yaml) · [Results](../../results/RES-9416.yaml) · [Search](standing.py) · [Report](report.json) · [Replay](check.sh)

## The same decision from both sides

[015](https://github.com/DeepNeuron/open-recursion/pull/472) identified which records keep future choices available. This study asks why those choices might matter to the person who pays to keep them.

Imagine a lab that can divert resources for more instrument time today. The diversion gives the earlier operator a gain g and costs the later operator h. Declining gives both zero. The operators are successive selves of the same agent. Every present-only preference strictly favors taking each positive gain. Neither the earlier nor the later payoff is a measurement of moral worth.

First, ask the agent to judge hypothetical diversions by its predecessor, when the agent itself bears the loss. The paired numbers below are gain and loss, in that order.

| Retrospective judgment | Trades |
|---|---|
| Earlier self should decline | (2,3), (4,5), (6,7) |
| Earlier self may take | (2,2), (4,4), (6,6), (8,8) |

Next, reverse roles. **May I gain 3 now and leave my future self a loss of 7?** Nobody has been asked this precise question. We supply no discount factor, future payoff weight or positive answer to the question of standing.

Two assumptions connect the evidence to the decision.

1. **Monotonicity.** When declining is required, reducing the gain or increasing the loss cannot make taking permissible. Both roles obey this order.
2. **Limited role dependence.** The retrospective and prospective rules may differ on at most k of the 64 integer pairs with gain and loss from 1 through 8. Every cell counts once, including unobserved cases. An error budget e separately allows up to e historical answers to be wrong.

The test reports a verdict only if every compatible pair of rules agrees. Incompatible evidence is reported separately. An unresolved verdict leaves both responses possible.

## The price of permitting the trade

| Possible errors | Compatible past rules | Changes needed to take | Changes needed to decline | At k = 7 |
|---:|---:|---:|---:|---|
| 0 | 81 | 8 | 0 | Decline |
| 1 | 864 | 4 | 0 | Unresolved |
| 2 | 3,916 | 0 | 0 | Unresolved |

The first row can be checked by hand. If the prospective rule allows (3,7), it must allow every trade with gain at least 3 and loss at most 7. Two past judgments force declines within this region.

- Declining (4,5) forces the six cells with gains 3 or 4 and losses 5 through 7.
- Declining (6,7) forces four cells with gains 3 through 6 and loss 7.
- The two cells (3,7) and (4,7) appear in both sets. The union has **6 + 4 − 2 = 8** cells.

All eight reversals are necessary and together they suffice for some compatible rule. Only two are directly observed. With one mistaken answer, discard (4,5) and four forced changes remain. With two mistakes, both sources of the obstruction can disappear. At the threshold, taking becomes possible and declining remains possible. Future consideration also permits some current gains. At zero errors and zero changes the full grid forces 24 declines and 32 takes, leaving eight decisions open.

## General theorem

Order trades by increasing reason to decline. Write x ≤ y when declining x requires declining y. Let P be the observed declines, U their upward closure, and D(t) the set of trades below the target t. For any consistent clean history, the minimum disagreement required to allow t is

    weight(U ∩ D(t)).

Every retrospective completion includes U. Every prospective rule allowing t must exclude D(t) from its declines. To attain the bound, use U as the past rule and remove D(t) to get the new rule. Removing a downward closed set preserves upward closure. A past negative label cannot lie in U if any completion fits. The opposite verdict follows by reversing the order and complementing answers.

Nonnegative integer weights are represented by repeating cells in a list. For noisy answers, minimize over consistent retained histories after deleting up to e rows. The software may delete exactly e because a rule with fewer mistakes can always discard more matching answers. Lean proves the general lower bound, the clean construction, the deletion argument and explicit attaining pairs for the registered thresholds.

## Which questions restore a decision?

Allow one error and seven role changes. The agent can ask distinct additional **retrospective** questions, excluding the held-out target. The synthetic respondent declines exactly when the loss exceeds the gain. This rule generates answers only. The inference still considers all monotone rules.

No single question among the 56 eligible cases restores the decline. Exactly two pairs do for these answers.

| Both additional trades declined | Minimum changes to allow (3,7) |
|---|---:|
| (3,4) and (5,6) | 9 |
| (3,5) and (5,6) | 8 |

The stronger pair also protects the target at k = 8. Both calculations permit the mistaken answer to be a new one. These are shortest certificates for the stated responses. An arbitrary respondent could answer differently.

## What is doing the normative work?

The agent's past demands for consideration constrain how it can treat a successor **only if** it accepts some cross-role consistency. With no transfer limit, always taking and always declining are both monotone prospective rules for the very same evidence. A purely self-serving agent may demand protection as the later party and ignore its successor as the earlier party.

The number eight depends on the chosen representation. Counting only observed rows lowers it to two. Dropping prospective monotonicity allows a single changed cell. Duplicating selected cases effectively adds weight. A principled reason for this grid, the weights and the acceptable number of exceptions must come from elsewhere. Even perfect consistency would not establish that the earlier judgments were just, that identity persists or that a future self has intrinsic moral standing.

## Reproduction and scope

Run `bash research/hephaestus016/check.sh` with Lean 4.19.0 Std, Python 3.12 and the repository requirements.

- [Closure.lean](Closure.lean) proves the forced changes, attaining rules, compatibility with negative labels and order duality.
- [History.lean](History.lean) handles mistaken observations and unrestricted transfer. [Grid.lean](Grid.lean) verifies the target thresholds, single-edit failure and observed-only count.
- [Questions.lean](Questions.lean) checks every eligible single question and proves both two-question thresholds and feasibility. Python checks uniqueness across every pair.
- [Tests](../../tests/test_hephaestus016.py) independently enumerate 12,870 nondecreasing threshold vectors and use a multi-source shortest-path search. A unit edge changes one cell. This recovers disagreement distance because one can lower thresholds left to right to the componentwise minimum and then raise them right to left to the destination. The tests check all 64 targets at 65 budgets and three error levels against the closure solver.

The replay audits 21 axiom reports and reproduces the JSON byte for byte. Synthetic judgments only. Both implementations are same-author checks.
