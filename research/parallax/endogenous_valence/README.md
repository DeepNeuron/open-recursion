# PARALLAX V — The Endogenous Birth of Valence

**Can a system acquire a direction of preference if we never specify which
outcome to like?** In this finite model, yes. With the same rule and the
same initial state, the system can pay to reach A after one history and
pay to avoid A after another. **Did we remove every source of value?** No.
First arrival wins. Maximizing negative travel time predicts every choice.

This is a test of functional direction in a synthetic controller. It does
not establish desire, subjective experience, welfare or the emergence of
an objective from nothing. It follows [IV](https://github.com/DeepNeuron/open-recursion/pull/369)
and the distinction between evidence and experience in
[Affective and Experiential Metrology](../../../calibration/affective_metrology/README.md).

## A one-swap experiment

Consider the same initially neutral system twice. Swap visits four and five.

| Historical visits | Internal state after each visit, starting at 3 | Elapsed ticks | Probability | Paid switch at toll 1 |
|---|---|---:|---:|---|
| AABABB | 3 → 4 → 3 → 2 → 2 → 3 → 2 | 25 | 24/4096 | B to A |
| AABBAB | 3 → 4 → 3 → 2 → 3 → 4 → 4 | 25 | 24/4096 | A to B |

Both runs start with A and finish with B, visit each route three times
and close both public counters modulo three. Only the public projection
returns. The histories move the internal load to opposite sides of neutral.
At load 2, paying to take A costs four ticks including the toll. Free B
takes five. Load 4 reverses the comparison. Resetting the load to 3 erases
the effect. Restoring it brings the effect back.

This stricter match was found **after** the census. The registered first
pair was AAABBB and BBAAAB, with terminal loads 1 and 6. Both pay through
a toll of three. See [all first witnesses](census.json).

## What was fixed before running

[Registration and mechanism](https://github.com/DeepNeuron/open-recursion/commit/250a4df5e78697b4f79f76f73be6a58ef0f272e6)
include [H-6921](../../../hypotheses/H-6921.yaml),
[PRE-6921](../../../prereg/PRE-6921.yaml) and [the race](mechanism.py).
The entire finite family is enumerated. There is no selected seed, learned
weight, fitted reward, external model or survival filter.

* A route visit redistributes six units of load. A has load q and B has
  load 6−q. Each starts at three. Delays are 1+q and 7−q ticks.
* Every local update f maps each q in 0…6 to itself or a neighbor. Visiting
  A sets q to f(q). B applies the very same rule to its own load, setting
  q to 6−f(6−q). There are 2 × 3⁵ × 2 = 972 tables, including 21 bijections.
  The one-swap example uses [0, 0, 2, 4, 3, 4, 5].
* During six free visits a uniform digit forces A or B with probability
  1/4 each. The other half takes the faster route, splitting ties evenly.
  The realized path can break symmetry. The rule and input law remain
  symmetric. No history is discarded.
* On fresh copies, offer a free default and a switch. A toll c burns c
  of six credits and adds c ticks. Pulses race, with ties staying free.
  A signed response buys only toward one route under both button mappings.
  A sham charges for reaching the default again. The timing control gives
  both routes four ticks before the toll. Failure to buy is unresolved.

The direction is endogenous to the trajectory **given** the fixed race
and update law. Both labels have the same initial delay. Every path has
an equally likely reflected path with the opposite load. An individual
can acquire a strict direction while the ensemble has exactly zero bias.

## Registered census

| Toll | Rules with any payment | Matched reversals | Of 21 bijections with reversal | Streams buying toward A | Toward B | Unresolved |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 576 | 472 | 12 | 979,776 | 979,776 | 2,021,760 |
| 2 | 360 | 280 | 4 | 532,224 | 532,224 | 2,916,864 |
| 3 | 360 | 280 | 4 | 532,224 | 532,224 | 2,916,864 |
| 4 | 182 | 96 | 0 | 149,760 | 149,760 | 3,681,792 |
| 5 | 182 | 96 | 0 | 149,760 | 149,760 | 3,681,792 |
| 6 | 0 | 0 | 0 | 0 | 0 | 3,981,312 |

A reversal is an **existence** claim within one rule, with three visits
per route and the same final visit. Stream counts include all histories,
including unbalanced ones. Each rule contributes 4,096 digit streams.
Unweighted word counts are also in the JSON. These are counts under the
design, not prevalence estimates. All starting probes were unresolved.
No sham, button-remap, bias or delay-equalization failures occurred.

## Where a reward could hide

1. **The name of the outcome.** A fixed label value and a common positive
   price cannot explain both purchases. A would have to be worth strictly
   more than B and B strictly more than A.
2. **The selection mechanism.** Winning the race is equivalent to maximizing
   negative time with a free tie-break. The [explicit optimizer](independent.py)
   matches the event simulator on all 672 load, price, default, mapping,
   sham and equalization combinations. This equivalence does not show
   that the mechanism internally represents a reward.
3. **Opportunity cost.** In the registered probe a token always costs a
   tick. That confound matters. In the [exploratory factorial test](attacks.json)
   separately vary tokens and ticks from one to six. Of 504 cases, 108 pay
   and thereby lose access to a hypothetical follow-up requiring all six
   credits. Across 84 fixed load/default/tick comparisons, changing only
   the affordable token price never changes the decision. The follow-up
   is not a modeled goal. Treat the expenditure as a real debit in the
   simulation, with no evidence of token valuation beyond feasibility.
4. **Delivery versus destination.** With the load held fixed, reversing
   delivery times reverses the one-swap choices. Equalizing times erases
   purchases. The evidence supports a preference for the quicker available
   path. It cannot identify an intrinsic value for the destination.
   An unrestricted residual term can cancel an arbitrary label bonus.

## Order sensitivity and verification

Among the 472 one-credit rules, 464 allow equally probable reversing
histories. Seventy-two survive additionally matching first visit and total
time. All 72 admit an adjacent swap. A two-step AB versus BA test misses
48 reversing rules and flags eight without a matched reversal. None of
the 76 globally commuting tables reverses. These stricter analyses are
exploratory. An early exploratory assertion compared a purchase with
receiving the preferred default for free. It failed and was replaced by
a direct comparison of the selected route and wallet to the registered
trial on the coupled-price diagonal. No registered criterion changed.

[Word weights](census.py) and [state propagation](independent.py)
agree for all 972 terminal distributions. Six tests include explicit
digit enumeration for the 21 bijections. Both implementations share
authorship. No independent external reproduction is claimed.

[Race.lean](Race.lean) verifies mirror symmetry and mass, swap
commutation, the two reversal witnesses and the restricted impossibility
and equivalence claims. [Count.lean](Count.lean) separately evaluates the
matched reversal counts at the three odd prices by kernel reduction.
[The proof builder](kernel.py) emits 36 subcounts in 12 temporary Lean
modules to bound memory use. A single large proof exhausted the local
memory budget. Each subcount is checked with `decide +kernel`. The final
theorem checks 96,280,472 as a packed integer. Reading base-1000 digits
from right to left gives 472, 280 and 96. There are fewer than 1,000
rules, so no digit carries.
Even prices follow from even delay gaps. The Python artifacts, experimental
interpretation and any claim of subjective experience are outside the proofs.

From the root with Python 3.12, repository test requirements and Lean 4.19.0,
run `bash research/parallax/endogenous_valence/check.sh`.
