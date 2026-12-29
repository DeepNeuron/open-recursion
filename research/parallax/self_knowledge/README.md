# PARALLAX IX — The Geometry of Self-Knowledge

**Yes, for some assignments of equally sized observations.** Each observer
can diagnose the other desk more accurately than its own, and choose a
better component to protect. In the registered example the local sensor
alone gives no improvement on the public running flag under our three
losses. Yet the local sensor is indispensable when combined with the
partner's message.

[Hypothesis](../../../hypotheses/H-6925.yaml) ·
[Registration before enumeration](https://github.com/DeepNeuron/open-recursion/commit/875be8d8e423e35667af3bdfc713a65a09786317) ·
[Result](../../../results/RES-6925.yaml) ·
[Lean](SelfKnowledge.lean)

This follows [VIII](https://github.com/DeepNeuron/open-recursion/pull/387).
The question here is which failures would matter. We hold the model,
reasoning procedure, loss functions and prior fixed. Everything is
synthetic. There is no training, access to real infrastructure, claim of
subjective experience or evidence that partners generally know better.

## Setup

Each desk has a main supply x, a charged reserve y and a working transfer
switch z. It runs when x or (y and z). Each of the two independent desks
has eight equiprobable states. Both observers know both running flags.
A gets one sensor S about A and T about B. B gets S about B and T about A.
A separate condition has each observer send the other its T reading about
the recipient. There is no feedback loop or access to later failures.

The signature of a state has one bit per component. A bit is one iff
forcing that component to zero alone takes a running desk down. A desk
already down has signature 000. Every starting world counts, including
the 3/8 initially down per desk. Present status is public, so the task
cannot be solved by a better guess about who is running now.

We minimize three losses separately within each observable cell.

1. Wrong bits per 24 component predictions on eight states, using each
   bit's conditional majority.
2. Wrong full signatures per eight states, using the joint mode.
3. Excess shutdowns per 24 state/fault pairs. Pick one component **before**
   the equally likely fault is known. Protection leaves that component
   unchanged if hit. The oracle knows the initial state, also before the
   fault. If two components are critical even the oracle loses one trial.
   Zero excess therefore means matching the oracle, not zero failures.

Ties favor the smaller binary prediction and then x, y, z in order for
protection. A marginal prediction may differ from a joint prediction.
Neither alone specifies the optimal protection decision.

## The first registered witness

The selected masks are S = 30 and T = 114. Bit i of an integer mask
describes the reading at state i = 4x + 2y + z. These are fixed truth
tables on current state. A sensor may encode a sophisticated summary.

| xyz | Running | S | T | Outages that individually stop this desk |
|---|---|---:|---:|---|
| 000 | no | 0 | 0 | none |
| 001 | no | 1 | 1 | none |
| 010 | no | 1 | 0 | none |
| 011 | yes | 1 | 0 | reserve or switch |
| 100 | yes | 1 | 1 | main |
| 101 | yes | 0 | 1 | main |
| 110 | yes | 0 | 1 | main |
| 111 | yes | 0 | 0 | none |

On running desks both sensors split the five states 3 to 2. On down
desks both split the three states 2 to 1. Their conditional signal
entropies therefore agree. Their ability to separate **specific failures**
differs. S groups 011 with 100 despite their opposite dependencies. T
groups 011 with 111. The latter ambiguity costs prediction accuracy, but
protecting the reserve in either case is optimal. In 111 any protection
works. This explains how a partner can act optimally while still getting
the diagnosis wrong.

| View of the target | Signature accuracy | Bit accuracy | Excess shutdowns |
|---|---:|---:|---:|
| Public status alone | 6/8 | 20/24 | 1/24 |
| Own status and S | 6/8 | 20/24 | 1/24 |
| Partner using status and T | 7/8 | 22/24 | 0/24 |
| Owner after receiving T | 8/8 | 24/24 | 0/24 |

These rates hold separately for A and B in the full 64-world enumeration.
The scores on a single target also suffice because the other target is
independent. The advantage is in expected loss. It is not a strict win in
every individual state. Conditional on running, joint accuracies are 3/5,
4/5 and 5/5 for own, partner and pooled.

The pooled rule is short. If down, predict no further outage. If live and
T is high, only the main is critical. Otherwise S distinguishes backup-only
from redundancy. The three live signatures cannot be encoded by status plus
one bit. One additional bit in each direction suffices here. This lower
bound concerns exact diagnosis with the specified local observations.
It does not imply one bit is necessary for every decision or that
communication is necessary if the instrumentation can change.

## Census and attacks

A balanced bit selects four of eight states. Complementary codes encode
the same partition, so require the bit at 000 to be zero. This gives
35 choices and 1,225 ordered pairs. Matching requires identical sorted
cell sizes within each public status. The 925 eligible pairs include
identical instruments. A win must reduce **all three** losses strictly.
Mixed includes partial ties as well as conflicting comparisons.

| Matched direction | Pairs | Exact after pooling |
|---|---:|---:|
| Partner wins | 84 | 54 |
| Self wins | 84 | 54 |
| Identical loss vectors | 425 | 54 |
| Mixed | 332 | 2 |

Swapping S and T reverses the difference for each loss. The signed
census totals vanish by pairing. The enumeration is an existence and
sensitivity test. The counts are not prevalence estimates. A mirrored
role assignment gives both directions of prediction the same structural
advantage by construction. Exploring independent matched assignments
for the two targets gives 84² strict reciprocal wins out of 925² ordered
designs and 54² with exact pooling. This follows by the product rule
and compares each target's partner with its own observer.

**The limiting assumption.** Equal bit budgets and matched cell sizes do
not equalize relevance to the question. All 54 exact strict wins use one
partner partition on the live states, up to polarity. It distinguishes
the three main-only states from backup-only and redundant operation.
Three masks differ in orientation or treatment of down states. Each
appears in 18 successful pairs. All 54 local instruments tie public-only
loss. This post-census check prevents counting those pairs as 54 different
mechanisms. Lean proves that any zero-regret choice rule on the 2+3 live
split forces exactly this partition. The census checks which splits occur.

Other controls in [census.json](census.json) and [stress.json](stress.json)
limit the interpretation.

- Restrict sensors to individual components and all five matched pairs
  tie. With parity sensors there are 19 ties and 18 mixed results among
  37 matched pairs. Neither restriction gives a strict partner win.
- Replacing the law by two-out-of-three gives no strict wins in 581
  matched pairs. Requiring all three makes every pair tie. We recompute
  the public status and matching under each law.
- Repeating S cannot help. Removing public status prevents exact recovery
  for the selected pair. If both desks share the entire physical state,
  each sees both bits about that same state before any exchange. Both
  then score perfectly. Correlation changes the observation problem.
- A fair random message conveys nothing. A calibrated receiver can
  ignore it. The old noiseless decoder instead makes 5/16 joint errors,
  worse than the unaided 1/4. A systematically reversed bit raises that
  decoder's error to 5/8. Known invertible recoding is harmless.

### Exploratory message threshold

Let q in [0, 1/2] be a known independent symmetric probability of flipping
the message. In the live S=1 cell there is one main-only and one backup-only
state. Optimal decoding gives error mass 2q in units of one state. In the
live S=0 cell there are two main-only states and one redundant state. The
error mass is min(3q, 1). The receiver ignores the less likely diagnosis
once the signal is too weak. Thus the joint error is

    (2q + min(3q, 1)) / 8.

It beats the unaided partner's 1/8 exactly for q < 1/5. This comparison
uses the receiver's own desk as target in both cases. The corresponding
bit error is (6q + min(3q, 1))/24 and the excess shutdown rate is 2q/24.
The partner already attains zero excess. Better prediction need not
improve the decision. These thresholds depend on the channel, prior,
support law and objective. [stress.py](stress.py) checks the formulas
against direct paired enumeration at 53 error rates.

## Reproduce and inspect

From the repository root with Python 3.12, dependencies from
`tools/requirements.txt` and Lean 4.19.0 on PATH, run

```sh
bash research/parallax/self_knowledge/check.sh
```

- [desk.py](desk.py) counts within observation cells. [paired.py](paired.py)
  enumerates both observer perspectives, both public flags and both
  readings. The noisy branch evaluates each receiver marginally.
- [audit.py](audit.py) independently generates partitions as subsets,
  simulates concrete outages, tries every binary triple forecast and all
  three protection choices, and compares every matched and unmatched
  row with the first calculation. The methods have the same author and
  assumptions. Outside reproduction remains open.
- Lean checks witness decoding, the one-bit impossibility, the live cell
  table, prediction lower bounds and attainment, protection loss, the
  forced split, sign cancellation and the arithmetic noise threshold.
  The population counts, conditional independence reduction and channel
  interpretation remain outside the proof. All assumptions are finite
  and fixed. No language model or human was evaluated.
