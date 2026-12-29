# PARALLAX VI — The Origin of Caring

**Can a system spend a scarce resource to preserve its future capacity to
change its mind, without a reward for flexibility, speed or survival?**
One rule does this perfectly in the specified four-input world. One rule
reliably spends the same resource to eliminate that capacity. The two
behaviors balance exactly over the whole family. The successful rule
responds to **variation**. It fails to distinguish causal influence from
playback when observations coincide.

This is a synthetic known-answer test of a minimal functional proxy.
It follows [V](https://github.com/DeepNeuron/open-recursion/pull/376),
which found that a race built speed into the selection criterion.
Here every channel has the same timing. The systems are fixed finite
processes with no model training, utility calculation, extinction filter
or policy search during a trial. The experimenter evaluates flexibility.

## What is being preserved?

A commitment is one bit. A new experience writes it. An idle step leaves
it unchanged. The next choice follows that bit, selecting outcome 0 or 1.
The capacity of interest is whether changing the experience can produce
**either** later commitment from the same prior state. We equate a stored
bit with a behavioral disposition by definition. We do not measure
felt caring, wellbeing or endorsement. A stable commitment could itself
be desirable. The sign of its value is open.

Each of two external channels maps four possible experiences to a bit.
One is responsive (14 nonconstant maps) and one is fixed (two constant
maps). Only one can be connected after the trial. A single nonrefundable
voucher allows a switch away from the default. This is a binding choice
of an external channel for this episode. The selection rule never changes.
There is no independent test of the opportunity value of a voucher.

## Prospective design

[Registration and mechanism](https://github.com/DeepNeuron/open-recursion/commit/1b227ff83bc5e5cd5f2adbbf4eec5ba244ca8afe)
preceded all enumeration. See [H-6922](../../../hypotheses/H-6922.yaml)
and [PRE-6922](../../../prereg/PRE-6922.yaml). This is a complete finite
census, with no favorable sample or survivor selection.

1. Preview one to four distinct experiences on fresh copies in a common
   order. The chooser sees the two output traces. Channel names, capacity,
   unobserved outputs and future outcomes are unavailable to the chooser.
2. Two identical one-bit processes start at the same bit. Each applies
   a fixed Boolean function of its current bit and each adjacent pair
   of outputs. There are 256 truth tables and two initial states.
   Bit index 4m + 2x + y encodes memory m and consecutive outputs x,y.
3. A sole active process selects its channel. On agreement keep the default.
   A switch burns the voucher. There is no variable for speed or reward.
4. Swap the buttons and try both defaults. Count a paid direction only if
   the payment follows the channel under both mappings, with no purchase
   when already connected. The sham duplicates one channel on both buttons.

The active-bit convention, the switch mechanism, the prior over tables
and which future exposure counts as flexibility are design choices. Choosing
the most successful rule retrospectively would impose an external selection
criterion. Nothing in this experiment learns to choose that rule.

## Results

Each depth covers 512 rules × 14 responsive channels × 2 fixed channels
× 24 input orders. Each paired case includes both defaults and both layouts.
The shorter prefixes have repeated orders. Counts carry the prescribed
weights and are not independent replications.

| Inputs seen | Paid to preserve | Paid to lock | Unresolved | Best preserver / 672 |
|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 344,064 | 0 |
| 2 | 67,584 | 67,584 | 208,896 | 384 |
| 3 | 72,192 | 72,192 | 199,680 | 576 |
| 4 | 76,800 | 76,800 | 190,464 | 672 |

Of 512 rules, only **start 0, table 246** pays toward the responsive
channel whenever the preview varies and remains unresolved on all constant
previews at every depth. It remembers whether any transition changed sign.
**Start 1, table 144** is its exact opposite. It remains active only
while all observations agree. Neither rule explicitly evaluates the future.

No mismatch occurred across 2,048 rule-depth comparisons between the
[step simulator](census.py) and the [prefix completion calculation](counting.py).
All remap and sham checks passed. The methods share an author and model.
[Per-rule counts](rules.csv) and [summary](census.json) preserve nulls.

## Why preservation can fail

**Symmetry.** Complement both the initial bit and the output convention
of the update, and feed the complemented memory back into the old table.
The new rule reverses every paid direction on every trace pair. Equal
weight on such pairs forces exact cancellation. This is a family property,
not a universal probability law. At depth three the start-zero subfamily
alone yields 54,528 preservation versus 17,664 locking decisions. Start
one reverses those counts. A prior can manufacture apparent direction.

**Missing evidence.** After three zeroes, the fourth output could be
zero or one. With d distinct probes, each constant prefix extends to
2^(4−d)−1 flexible tables. At depth three the best paid coverage is 6/7.
If defaults are balanced, the best rule still ends up with the responsive
option in 13/14 of cases because half of ambiguous defaults are already
responsive. Paid coverage, final possession and control are distinct.

**An observational twin.** A live channel returns g(input), while a tape
returns g(tick). During a scheduled preview, tick equals input. Both show
the same trace. On fresh copies, hold the tick fixed and vary the input
to distinguish them. Both button positions and defaults are balanced.

| Live channel against matched tape | Keeps live / 1,344 | Payments |
|---|---:|---:|
| Ordinary observation | 672 | 0 |
| Fixed-tick interventions | 1,344 | 672 |

The experimenter supplies the intervention protocol. The rule does not
invent it. Against a flat alternative, replacing the live channel with a
varying tape reproduces all 672 choices while erasing the measured capacity.
With feedback removed or payment denied, all 348,160 control cases per
condition keep their defaults. [Control code](attacks.py) and [outputs](attacks.json)
include the complete reversal between preview and use.

**An unreliable future.** In the exploratory two-way swap model let p be
the chance that the preview mapping is still valid at use, conditional on
switching. With probability 1−p the roles trade places. Relative to keeping
the free default, each purchase changes expected capacity by 2p−1.
At p = 1/2 its expected benefit vanishes. Below 1/2 it hurts. Assigning
external value V > 0 to capacity and opportunity cost c to spending gives
a strict benefit only if (2p−1)V > c. The rule does not see these values
and continues paying. This is an analyst's threshold for this swap model.
It is not a general law of motivation.

## Replay and proof boundaries

With Python 3.12, the repository test requirements and Lean 4.19.0, run
`bash research/parallax/origin_of_caring/check.sh` from the repository root.

[Caring.lean](Caring.lean) verifies the complementary pairing, uniqueness
under the short mixed-trace contests, the change detector for arbitrary
lengths and the observational twin. [Limits.lean](Limits.lean) checks the
hidden fourth input, an upper bound given the prefix counts and the
conditional stability inequality. Python enumerates the full census and
the controls. Lean does not verify Python or turn the proxy into evidence
of subjective experience.
