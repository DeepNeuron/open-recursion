# HEPHAESTUS-013 · The Geometry of Worthwhile Questions

**When should a perfectly accurate question be retired?** In this experiment, the decision maker stops paying for an answer before the answer loses all decision value. Later the very same measurement becomes worthwhile for a different decision.

[Registration](../../prereg/PRE-9413.yaml) · [Results](../../results/RES-9413.yaml) · [Search](worth.py) · [Report](report.json) · [Replay](check.sh)

## A decision about an instrument

A laboratory can keep an instrument or switch. Switching sets the reference payoff to zero. Keeping yields

    valuation θ + residual effect − forward price d.

The forward price includes only costs and opportunities that still depend on the choice. Past spending changes nothing by itself. A residual consists of two independent fair bits. Unequal bits give +2, equal bits −2. The forecast and observation accuracy stay fixed throughout the price sweep.

The system is given a family of payoff models, with an unknown stable integer θ between 0 and 12. Two earlier strict choices without a residual kept at price 2 and switched at 6. Filtering leaves **θ ∈ {3, 4, 5}**. No example labels a question as useful. No probability distribution over valuations is imposed.

For each value the system optimizes expected payoff over the four physical states. It recommends only a policy that maximizes under *every* surviving valuation. An empty intersection asks for clarification. It does not score indecision as an action or average away disagreement.

## Which question survives?

A single raw bit costs 1/8. The second may be purchased conditionally. A configurable binary question costs 1/4. Enumerate both immediate actions, seven nonconstant partitions up to polarity with four decoders each, and two choices of first raw bit with six possible continuations on each branch. There are 102 policy descriptions.

At d = 4 exactly three descriptions maximize for every θ. One asks **do the bits differ?** The others read both bits in either order. All three keep on unequal bits and switch on equal bits. The direct question costs the same as two reads. Each raw observation by itself is worth zero before fees. Eliminating every individually useless observation would destroy a useful experiment.

| Forward price | Common paid-menu result | Interpretation |
|---|---|---|
| 4 | Ask about equality | Net gain over the best immediate action is 1/4, 3/4 or 1/4 for θ = 3, 4 or 5 |
| 5.5 | Clarify | At θ = 3 skip the test, at 4 tie, at 5 buy it |
| 6.5 | Switch without paying | The test still ties for θ = 5. It loses for the others |
| 6.75 | Switch without paying | Free perfect information is still worth 1/8 for θ = 5 |
| 7 | Switch even with free information | At θ = 5 a favorable residual can still produce a tie |
| 8 | Switch in every world | All surviving valuations strictly prefer switching |

There are three distinct conclusions. A particular purchase can lose money. Free information can lose all incremental value. Finally the same action can be strictly better in every remaining state. The last two statements differ at ties.

## General stopping certificate

Write Δ for the advantage of keeping rather than switching in each world, including any positive probability weight. Let P be the sum of positive advantages and N the sum of absolute negative advantages. With no information the best gain is max(P−N, 0). With free perfect information it is P. Their difference is

    value of perfect information = min(P, N).

[Retire.lean](Retire.lean) proves the identity for integer lists, including rational cases after scaling. It is zero exactly when all advantages are weakly of one sign. This is equivalent to the existence of a common optimal action across the supported worlds for that valuation. A fee-paying adaptive policy also terminates with an action and a bill in each world. Its net gain plus its fees cannot exceed P. If one fixed action dominates, positive expected fees strictly reduce value. The argument assumes inquiry changes only knowledge and has no other use. It does not apply unchanged to actions that also repair the device, preserve options or carry intrinsic value.

### Price boundaries

The two possible advantages are L = θ−2−d and H = θ+2−d. Free information is worth max(0, 1−|θ−d|/2). Each first raw read leaves the same fair pair L,H. A second read should be bought only if its incremental benefit covers its cost. In each such cell the best paid total, summed over its two equally likely states, is

    max(max(0,L+H) − 2c, max(0,L) + max(0,H) − 4c),

where c = 1/8. The first term stops after one raw read. The second buys both or uses the best binary partition. Both terms can be attained. A strictly profitable question exists exactly when L < −4c and H > 4c.

[Threshold.lean](Threshold.lean) checks this optimization, complementarity, inferred valuations and upper price boundaries in integer ticks of 1/8. [Clarify.lean](Clarify.lean) derives the following common optimal policies, including ties, without using the sampled prices as a lookup table.

| Price range | Common optimum |
|---|---|
| d ≤ 1.5 | Keep |
| 1.5 < d < 3.5 | None |
| 3.5 ≤ d ≤ 4.5 | Ask and condition the choice |
| 4.5 < d < 6.5 | None |
| d ≥ 6.5 | Switch |

### When to ask about priorities instead

**Exploratory extension.** In the two gaps, 30 of the 65 sampled prices, the endpoint valuations disagree strictly about whether to buy evidence. One additional strict comparison without the residual suffices. For example at d = 5.5, ask whether keeping is preferable at a reference price of 4.5. A yes leaves θ = 5, which favors measurement. A no leaves θ = 3 or 4, which both admit switching immediately. A comparison at 3.5 also works. The Lean proof covers every integer tick under the declared assumptions. Comparisons must be truthful and stable. Their cost is outside this experiment.

This extends [012](https://github.com/DeepNeuron/open-recursion/pull/466) in the spectrum of normative agency. The system infers the relevance of a question under possible commitments. It cannot infer the authority or full content of those commitments. A compensable valuation of 5 and the same valuation with a hard veto at price 6 fit both historical choices. They diverge under a favorable residual at 6.25. A hard prohibition changes which actions are available. An economic stopping threshold need not be such a prohibition.

## A question can return

At price 8, split switching into two implementation routes. A matched route pays zero and a mismatch costs 2. The physical states, prices and question are unchanged. Each fixed route averages −1. Keeping averages at most −3. Measuring parity and selecting the matching route yields −1/4, a **net gain of 3/4**. Across 354 policy descriptions, only the direct parity question and the two equivalent full-read policies jointly maximize.

The measurement no longer helps decide **whether** to switch. It matters for **how** to switch. Retirement is indexed to a decision, action menu, stakes, forecast and horizon. Changing those conditions requires checking again. The rule here is a synthetic value-of-information calculation, not personal advice or a biological claim.

## Reproduce

Run `bash research/hephaestus013/check.sh` with Lean 4.19.0 Std, Python 3.12 and the repository requirements. The script audits axiom reports, reproduces the JSON byte for byte and runs the HEPHAESTUS tests. [Tests](../../tests/test_hephaestus013.py) compare enumeration with independent backward induction for both menus, all 65 prices and all three valuations. The reduction from physical policies to cells is written. Lean checks the binary optimization and route payoff arithmetic. Python checks full policy counts, the route search, changing valuations and the veto counterexample. Same-author checks only.
