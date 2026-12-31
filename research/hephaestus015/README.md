# HEPHAESTUS-015 · The Geometry of Endogenous Commitment

**Can an intelligence discover that something deserves to be preserved before being told to preserve anything at all?**

It can identify what a future decision maker would lose before knowing what that person will want. That gives a reason to prefer a design whenever keeping more options is free and future choices are all that count. It leaves open whether preserving those options is worth a sacrifice.

[Hypothesis](../../hypotheses/H-9415.yaml) · [Registration](../../prereg/PRE-9415.yaml) · [Results](../../results/RES-9415.yaml) · [Report](report.json) · [Replay](check.sh)

## A lab with no assigned future task

In [014](https://github.com/DeepNeuron/open-recursion/pull/468), the system had to maintain permission through every future fault. Here there are no forbidden states, examples of past choices, named priorities or preservation rewards. A lab gets one opportunity to record a sample before the future question is known. We compare what different records will allow a later decision maker to do. The comparison itself is an assumption about what counts.

Eight equally likely worlds are labeled by three bits x, y and z. The lab has four one-bit readings. The symbol ⊕ denotes exclusive OR.

| Slot | Original | One winning design |
|---|---|---|
| A | x ⊕ y ⊕ z | x ⊕ y ⊕ z |
| B | y | y |
| C | z | z |
| D | y ⊕ z | **x** |

The lab can keep the original or replace one slot by any Boolean function of the sample. It knows the measurement table. Exactly one reading later goes missing and the decoder knows which one. The design is fixed before the task and loss are revealed. The decoder may choose any action from the same menu for each surviving observation.

Without a loss the original already identifies every world. Lose A and worlds 000 and 100 now agree on all remaining readings. So do the other three pairs differing only in x. The original can still answer y perfectly. It can do no better than a guess on x.

The replacement removes D, which could always be reconstructed from B and C. It adds x. Lose A and the three raw bits remain. Lose any one raw bit and A plus the two surviving bits recover it. This design **discards an existing measurement to protect the ability to answer questions that have not been posed**.

## A comparison that needs no list of goals

For two deterministic observations F and G of the same world, the following conditions are equivalent.

1. Every policy using G can be implemented from F with exactly the same action in every world.
2. Some translation of F reconstructs G.

Composition gives the forward capability from a translation. For necessity, use the policy that returns G itself. Taking G to be the world gives a test for preserving all possible decisions. F must distinguish every pair of worlds. Even a single collision can be exposed by a binary goal labeling the pair differently.

This is a weak ordering of attainable decisions. An agent with a fine record can ignore information. The implication for utility assumes that only the world and final action affect payoff, and that translation and decoding are free. No prior over tasks or distribution over erasures enters the ordering.

## What the search discovered

[The search](commitment.py) scores partitions first. It includes 4 × 256 labeled replacements, counting copies of the unchanged design separately. The free original is also evaluated as the baseline. The worst erasure leaves the original with four distinct observations.

| Smallest number of distinct observations after one erasure | Replacement designs |
|---:|---:|
| 4 | 370 |
| 5 | 336 |
| 6 | 264 |
| 7 | 48 |
| 8 | 6 |

All six winners retain A. Up to flipping the answer, they replace B with x ⊕ z, C with x ⊕ y, or D with x. No copy or inversion of an existing reading wins. Truth tables in the report use bit 4x + 2y + z for that world's answer.

As a separate check, take all 256 binary prediction goals and score each after its hardest erasure. The original answers 16 goals perfectly. Each winning design answers all 256 perfectly. These counts have no implied task probabilities. The [tests](../../tests/test_hephaestus015.py) independently enumerate column assignments and check that every pair of recorded words differs in at least two positions.

## Paying before a goal exists

A constant payoff makes any positive replacement fee strictly worse. There is no strictly positive fee supported by every goal. To justify paying, **choose an additional criterion**. Here we minimize the largest expected shortfall from a costless, fully informed decision over tasks and erasures. Expectations use the eight equally likely worlds. Each task gives a payoff between zero and one for each world and action, with eight available actions. The fee is charged once per sample.

If a record partitions the worlds into m observation groups, the sharp worst shortfall is

    (8 − m) / 8.

Choose a representative in each group and imitate the fully informed action for that world. This loses at most one unit in each remaining world. The single task of guessing the world attains this bound in every partition, since only one guess per group can be right. The same reasoning works for any finite uniform population with enough actions.

| Criterion | Original | Robust replacement at fee c |
|---|---:|---:|
| Worst shortfall including fee | 1/2 | c |
| Shortfall for a constant task | 0 | c |

Below 1/2 the six winners minimize worst shortfall. At 1/2 they tie the original. Above 1/2 the original wins. This threshold is conditional on worst-regret protection and the chosen payoff scale. It is no evidence that a system must value its future agency.

## Where the conclusion breaks

- **A different objective.** If the objective rewards leaving two worlds indistinguishable to a record holder, a finer record can be worse even at zero fee. Ignoring a reading later cannot undo disclosure. This is a scope example outside the registered action-only payoff family.
- **A different fault.** Every winner has a pair of worlds producing the same received word after one undisclosed bit flip in each. A missing slot and a silently wrong slot require different guarantees.
- **A different authority.** The model grants a future decision maker unrestricted use of the record. Nothing here establishes who should have that power. The result is instrumental and synthetic.

## Verification

Run `bash research/hephaestus015/check.sh` with Lean 4.19.0 Std, Python 3.12 and the repository requirements.

- [Future.lean](Future.lean) proves the simulation criterion, a separating binary goal and the record-dependent counterexample.
- [Slots.lean](Slots.lean) verifies the exact set of six winners over all 1,024 replacements by kernel reduction, their strict capability improvement, the original partition, the copy obstruction and the silent-error collisions.
- [Regret.lean](Regret.lean) proves the cell and aggregate bounds in bounded integer payoff ticks, including scaled rationals, and the fee comparison. The extension to real payoffs by the same representative argument is written above. The mapping from the finite observations into the cell bound is checked computationally in Python.
- The replay audits 17 axiom reports, compares the JSON byte for byte and runs the HEPHAESTUS tests. Same-author checks only. No hardware measurements.
