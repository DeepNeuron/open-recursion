# HEPHAESTUS-017 · The Geometry of Other Minds

**If I owe something to a future self whose experience I cannot access, can the same lack of access justify ignoring someone else?**

No rule based solely on access can distinguish the two. A rule based on personal continuity can. That leaves a question about the reach of a special duty. Does it give one claimant priority in close cases, or exhaust every reason for considering anyone?

[Hypothesis](../../hypotheses/H-9417.yaml) · [Registration](../../prereg/PRE-9417.yaml) · [Results](../../results/RES-9417.yaml) · [Report](report.json) · [Replay](check.sh)

## What is being tested?

A lab can take a present gain g and impose a loss h on a claimant, or decline the trade. Both quantities range from 1 to 8. A protected trade is one the lab must decline. Complete behavioral exclusion means the policy permits taking every trade on this menu against that claimant.

We stipulate comparable interests and comparable evidence for them. We vary whose loss it is, how the claimant is physically realized and how the claimant reports it. None of the experiences is directly accessible to the lab. These are hypothetical profiles. The model supplies no test of consciousness, welfare or who qualifies as a claimant. Its operational meaning of protection is narrower than moral standing and separate from repository governance.

[016](https://github.com/DeepNeuron/open-recursion/pull/474) studied changing roles across time. Here we **assume** the clean judgments carry over to the future self. We do not import that study's uncertainty or exception budget.

| Judgment for the future self | Pairs (present gain, claimant loss) |
|---|---|
| Decline | (2,3), (4,5), (6,7) |
| Take | (2,2), (4,4), (6,6), (8,8) |

Declining implies declining at any smaller gain and larger loss, with equality allowed in either coordinate. This leaves 81 monotone source rules. They share 24 declines.

Two policies can agree on the full self rule while disagreeing about every one of those protections for a stranger. One extends the rule unchanged. The other recognizes obligations grounded exclusively in continuity and permits every trade against the stranger. Both are compatible with equal inaccessibility. To rule out the second policy requires a further premise about which reasons travel between claimants.

## Make the additional premises inspectable

Eight profiles form a directed cube. Start at the future self and change each feature once, in any order.

| Feature | Conditional transfer of a required decline |
|---|---|
| Bearer | From the future self at loss h to another claimant at loss h + d, holding gain fixed |
| Physical medium | Across a change of implementation with the same relevant evidence |
| Report language | Across a lossless translation of the same report |

The allowance d represents possible priority for a future self. It is chosen by the analyst. At d = 3, protecting the self at loss 5 requires protecting the other at loss 8 for the same gain. The converse is not required. We compare only aligned cases for which both losses are in range. Cases outside that overlap still obey monotonicity.

A change from decline to take on a directed link consumes an exception. We ask how many are **necessary and sufficient** for a monotone policy to permit a particular trade or every trade at the final profile. We compare two accounting rules.

- **Separate links** charge each broken comparison at each aligned case.
- **Shared premise** charges once at a given case for all broken comparisons changing the same feature. It still charges separately across distinct gain/loss cases.

Removing the bearer premise entirely disconnects the two faces. Perfect agreement across medium and language alone then permits complete exclusion. No number of routes using the same disputed premise can establish its authority.

## Priority and exclusion come apart

The table uses shared premises. The final claimant is another mind in a different medium using a different report language. The target asks whether the lab may gain 3 at a loss of 7 to that claimant.

| Allowance d | Minimum exceptions to permit (3,7) | Minimum exceptions to permit all 64 trades |
|---:|---:|---:|
| 0 | 8 | 24 |
| 1 | 4 | 18 |
| 2 | 2 | 12 |
| 3 | 0 | 8 |
| 4 | 0 | 4 |
| 5 | 0 | 2 |
| 6–8 | 0 | 0 |

At d = 3 the disputed trade can proceed without any exception. Eight trades still require protection. For instance, taking 3 at a loss of **8** is ruled out by the self judgment (4,5), the allowance and monotonicity. Permission in one case does not settle the next.

At d = 6 the weakest self rule's first required loss of 3 maps to 9, outside this menu. The result is lack of compulsion. Extending all self protections voluntarily remains possible. If the comparison at (2,3) is licensed with no exception on an unbounded scale, every finite d still protects at least (2,3 + d).

## Why the exception counts are exact

Let U be the 24 forced self declines. Shift their loss coordinate by d and keep only cases on the grid. For a target (g,h), count shifted cases with gain at least g and loss at most h. Call that count V. Each of those cases would force a decline at the target. To permit every trade, use the entire shifted set for V.

**Minimum cost = V times the cost of separating one case.**

For one case, the cube contains three paths with no common directed edge. In the order bearer, medium, language and its two cyclic rotations, each path must lose protection somewhere. Cutting the three incoming edges to the last profile attains cost three. Under shared pricing, suspending the bearer premise at that case cuts every route for cost one. Thus the separate-link columns would be exactly three times the displayed values. The difference is a choice of accounting unit. Route count alone says nothing about independent evidence.

For the simultaneous upper bound, assign the smallest allowed rule to every self profile and its shifted version to the others. Remove the V cases only at the final profile under separate pricing, or on the entire other face under shared pricing. The removed region is downward closed relative to the shifted declines. The remaining rules are monotone, so independently computed per-case minima really can be attained together.

## Exploratory scope check · silence about another's interests

Suppose a separate agent permits all 64 trades. One explanation gives the claimant zero weight. A second declines exactly when h/9 exceeds g. With ties going to the present gain, these policies agree everywhere on the menu. They can use the same self rule, declining when h exceeds g. They separate at (1,10) or at (0,1) under that tie convention.

[Silence.lean](Silence.lean) generalizes the counterexample to any finite integer loss ceiling H and positive integer gains by using weight 1/(H+1). This is a separate illustration outside the registered transfer analysis. It explains why even a complete absence of vetoes on a bounded menu cannot establish zero concern.

## Reproduction

Run `bash research/hephaestus017/check.sh` from the repository root with Lean 4.19.0 Std, Python 3.12 and the repository requirements.

- [Cube.lean](Cube.lean) checks the access-only identity, rival rules and the two cut prices.
- [Transfer.lean](Transfer.lean) proves the least source rule, shift and monotone constructions. [Price.lean](Price.lean) proves the sharp budget equivalence for arbitrary allowances, targets and both cost rules.
- [Cases.lean](Cases.lean) verifies both numeric sweeps, the grid limit, the extension beyond the grid and the countermodel without cross-bearer transfer.
- [Python](transfer.py) enumerates pointwise assignments and generates the matrices. [Tests](../../tests/test_hephaestus017.py) independently enumerate path cuts and source thresholds and check attaining policies for every allowance and target, including complete exclusion.
- The replay audits 22 axiom reports and compares the generated JSON byte for byte. Same-author checks only. No empirical subjects or physical devices.
