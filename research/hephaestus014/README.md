# HEPHAESTUS-014 · The Geometry of Non-Negotiability

**Can an intelligence discover when a tradeoff should become a constraint without being told what is sacred?**

It can discover that accepting an offer would destroy its ability to keep a commitment. That conclusion requires a commitment in the first place. Here the system must preserve permission through every allowed future fault. Nobody labels a particular channel or trade as sacred.

[Hypothesis](../../hypotheses/H-9414.yaml) · [Registration](../../prereg/PRE-9414.yaml) · [Results](../../results/RES-9414.yaml) · [Exact report](report.json) · [Replay](check.sh)

## One offer, three outcomes

A lab has four channels. A trade gives up one available channel for a reward. An alternative move repairs up to *k* missing channels. After each repair, including a no-op, nature can remove one channel or none. After a trade control returns directly. A loss set must remain permitted at each step. There is no assumed distribution over faults.

The lab infers that losing both A and B or both C and D is forbidden. All other loss sets are permitted. Consider an offer for B.

| Already missing | Repair capacity | Trade B | Reason |
|---|---:|---|---|
| Nothing | 1 | Available | Repair B next. At most one channel will be missing after the fault. |
| A | 2 | Excluded immediately | Losing AB directly violates the rule. |
| C | 1 | Excluded by future risk | BC is permitted today. Every next move admits a forbidden outcome. |
| C | 2 | Available again | Repair BC together. The next fault leaves at most one loss. |

From BC, repairing B leaves C exposed to a D fault. Repairing C leaves B exposed to an A fault. Doing nothing exposes both. Trading A or D immediately completes a forbidden pair. **No higher offer changes this transition graph.** A change in repair capacity does.

The inferred immediate rule is identical in both repair regimes. With one repair, exactly five states admit indefinite preservation, the healthy state and four single losses. With two repairs, all nine permitted states do. Availability leaves room for a price decision. It does not require taking the trade. If no preserving action exists, report infeasibility.

## Which refusals mean never?

[013](https://github.com/DeepNeuron/open-recursion/pull/467) left an ambiguity between a high cost and a veto. For isolated hypothetical offers, assume a stable deterministic answer

    accept(s, p) iff permitted(s) and p > cost(s).

No subsequent fault or repair enters this comparison. A rejection at a tie is intentional. These are simulated choices. No real boundary needs to be tested.

For **any finite transcript** from this model, keep the costs of permitted bundles and give every prohibited bundle the largest observed offer as its ordinary cost. This all-finite model reproduces every response, even along a finite adaptive path. A larger offer could distinguish that particular alternative. No finite maximum excludes all such alternatives. An observed acceptance, conversely, contradicts an unconditional veto for that bundle under the same conditions.

Now impose an independently justified upper bound of 12 on total ordinary cost. The least uniformly diagnostic integer offer is 13. The synthetic respondent has cost 3 per missing channel. At 13 the comparisons reveal permission alone. A wrong ceiling can manufacture apparent vetoes. For example, an ordinary cost of 13 for every apparently prohibited bundle exactly reproduces the observations at 13.

## How many comparisons?

Assume the healthy state is permitted and every subset of a permitted loss set is permitted. This leaves 167 possible rules. The learner receives only offers and responses. It has no list of protected channels.

| Comparisons | What they establish for this respondent | Compatible rules |
|---:|---|---:|
| 0 | Structural assumptions only | 167 |
| 2 | Refuse AB and CD. BC cannot be maintained with one repair. | 47 |
| 4 | Also accept BC and AD. All four trade conclusions above follow, including immediate permission for BC. | 4 |
| 6 | Also accept AC and BD. Every loss set is classified. | 1 |

**Exploratory extension.** The two shorter certificates were sought after the full search. With only the two refusals, BC might already be forbidden. The additional acceptances establish that BC is immediately allowed and cover every singleton. [Partial.lean](Partial.lean) proves sufficiency. [partial.py](partial.py) checks minimality and uniqueness by enumerating comparison subsets over the registered class. These are shortest explanations for the observed respondent. Choosing which comparisons to make from scratch is a separate problem.

The adaptive search starts with all 167 rules and minimizes the largest remaining branch depth, breaking ties by numeric mask. It uses eight comparisons for this respondent. **Ten are necessary and sufficient in the worst case.** A rule permitting exactly loss sets of size at most two can change any pair or triple answer individually. A correct path for that rule needs all six pairs and four triples. For the upper bound Lean checks a complete decision tree. Every refusal eliminates supersets and every acceptance eliminates subsets until no unknowns remain.

## Reproduction and scope

Run `bash research/hephaestus014/check.sh` from the repository root with Lean 4.19.0 Std, Python 3.12 and the repository requirements. Masks A, B, C and D use bits 1, 2, 4 and 8. A set bit means a loss.

- [Choice.lean](Choice.lean) proves finite mimicry and the sharp price criterion for arbitrary bundle types.
- [Boundary.lean](Boundary.lean) proves recovery from six comparisons. [Strategy.lean](Strategy.lean) verifies the adaptive tree and mandatory queries using ordinary kernel reduction.
- [Recovery.lean](Recovery.lean) defines viability by an invariant with a preserving move at every member. It proves the exact regions and transfers the six observations to the trade conclusions. A controller can remain inside the invariant by choosing a witnessing move each round. In the excluded permitted states every move can fail on the next step.
- [boundary.py](boundary.py) finds the model by minimax search and iterates the greatest fixed point. [Tests](../../tests/test_hephaestus014.py) cross-check antichains, every adaptive leaf, invariant subsets, ties, contradictory answers and a false cost ceiling. The tests also remove each veto separately and recover the trade.

This is a synthetic result in the spectrum of normative agency. The assumptions supply the authority of the vetoes, the ceiling, stable choices and the requirement of preservation against every listed fault. Changing any of them can change the conclusion. The experiment cannot decide whose preferences ought to govern, validate a real device or grant permission to override a stated boundary. Same-author verification only.
