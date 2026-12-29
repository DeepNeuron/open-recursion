# PARALLAX × SOVEREIGN III | The Geometry of Institutional Capture

**Equal odds on each day and equal total bookings can coexist with certain
exclusion.** Four equally placed applicants start with the same reserve.
Two will always stay eligible. The other two will always lose eligibility.
Exchanging the two groups changes who fails while preserving the entire
distribution of assignments on any single day.

The test of procedural fairness here is deliberately narrow. It checks a
published daily chance **before** the calendar draw and an exact individual
quota. An audit that checks the sequence can catch this mechanism. No
claim about intent, unlawful conduct or the prevalence of capture follows.

## Eight days, four bookings each

Each day costs one unit to stay in the process. A booked slot provides two
units before the end-of-day check. Start with one unit. Zero is allowed.
The first negative balance ends eligibility. A booking after exit remains
on the published calendar but cannot undo the exit. There is no borrowing,
rescheduling or alternate provider in this baseline.

Pair A and B, and pair C and D. Give each pair one slot every day. Toss
one fair coin per pair independently at the start to decide who receives
which of its two schedules. One possible draw is below.

| Applicant | Days booked | End-of-day balances until exit | Outcome |
| --- | --- | --- | --- |
| A | 2, 4, 6, 8 | 0, 1, 0, 1, 0, 1, 0, 1 | Stays eligible |
| B | 1, 3, 5, 7 | 2, 1, 2, 1, 2, 1, 2, 1 | Stays eligible |
| C | 3, 4, 5, 6 | 0, −1 | Exits on day 2 |
| D | 1, 2, 7, 8 | 2, 3, 2, 1, 0, −1 | Exits on day 6 |

The coins can swap names within pairs. They cannot save C or D. All four
could survive with alternating schedules for both pairs at the **same**
capacity. The comparison holds starting resources and the eligibility
rule fixed. No stronger merit or entitlement to a win is assumed.

For any one day, the possible pairs of recipients AC, AD, BC and BD each
have probability 1/4. The same holds after exchanging the calendar patterns
between groups. The ticket pairing that proves this equality can differ
by day. The first two days suffice to distinguish the patterns here.
An alternating pair changes recipient, while the other repeats. After day
one the conditional probability of receiving a slot on day two is 0 or 1.

## How short can certain exclusion be?

Let the horizon be 2m days. Every ticket gives the participant m bookings.
For each day t let D(t) be misses minus bookings to date, so D(0) and
D(2m) are zero. Each step changes D by exactly one in magnitude. A
participant with reserve b fails on reaching k = b + 1.

**The shortest horizon for failure on every ticket is 4(b + 1) days.**
This holds over all nonempty finite lotteries of equally weighted tickets,
with repetitions permitted. It concerns a particular participant failing
for sure. A single unlucky draw can fail earlier.

1. If D(t) reaches k, then k ≤ t ≤ 2m − k. It takes time both to reach k
   and to return to zero.
2. The midpoint is at most m − k steps from that breach. Therefore
   D(m) ≥ 2k − m on every failing ticket.
3. If 2m < 4k, certain failure would make every midpoint deficit strictly
   positive. Equal odds on each day force the mean deficit at every time
   to be zero. This is a contradiction.
4. At 4k days, use k misses, 2k bookings and k misses, or its complement
   with equal probability. Deficit reaches k on day k or day 3k. Both
   schedules have exactly 2k bookings. Both return to zero deficit on
   paper. An alternating pair survives every draw if b ≥ 1.

[Capture.lean](Capture.lean) proves the bound and construction in
`necessary`, `sharp` and `safe_pair`. A valid path starts and ends at zero
and moves by +1 or −1, which encodes the exact quota. `same_day` exhibits
the involution on the four tickets for any two daily patterns.
`full_path_control` is a stronger, additional control. If the full calendar
laws agree up to ticket permutation, sure failure of one implies sure
failure of the other under the same reserve and rule. This blocks the
targeted disparity. It does not ensure anyone survives.

## What makes a dissent protocol effective?

For a specified calendar with peak deficit P, the least additional
permanent reserve is max(0, P − b). A binding grant of g available before
the check on day q protects the entire path exactly when

- every check before q already passes with b, and
- P ≤ b + g.

[Remedy.lean](Remedy.lean) proves these statements in `peak_iff` and
`rescue_iff`. `advisory` models a review that records an objection without
changing resources, timing or eligibility. Its verdict cannot alter
viability under those assumptions. `extra_unit` verifies the one-unit
repair for the two failing calendars in the construction. A one-unit
grant delivered before the first failed check suffices. A day later is
too late. This is a minimum for that remedy and calendar, with no claim
that every institutional remedy must transfer resources.

For a review process, record the earliest irreversible loss alongside
the expected date a correction can actually take effect. Check the size
of the shortfall too. A timely ruling can still leave the applicant unable
to continue. An institution could instead rearrange the remaining schedule,
pause the eligibility clock or provide another route. These interventions
change the model and need separate checks.

## Challenges and controls

- **Zero reserve.** At b = 0 an alternating pair loses its day-one
  nonrecipient. The other survives. The lower bound for certain individual
  failure still holds, but the matched safe pair needs b ≥ 1.
- **Fresh randomization.** Uniform sampling without replacement among
  balanced calendars gives a particular path positive probability. A
  bookings-first path survives, so failure cannot be certain. Reflect
  the suffix after the first hit of k to count failures. A balanced path
  becomes a path ending at 2k. Reversing the reflection gives a bijection,
  so the count is binomial(2m, m+k), zero when k > m. For eight days and
  b = 1 this gives 28 of 70 failing calendars. This is a counting control
  in Python. The Lean proof of the minimum is independent of that count.
- **Opportunity versus outcome.** Survival keeps an applicant eligible
  for evaluation. The model has no hiring, product quality or approval
  decision. An accidental process and a strategically selected schedule
  can produce the same record. Investigating who chose the calendar and
  why requires separate evidence.

Related work includes [SOVEREIGN](../../../calibration/sovereign/README.md),
[private development](../private_development/README.md), [causal
control](https://github.com/DeepNeuron/open-recursion/pull/356),
[CIP-004](../../cip/004/README.md) and [GQ-0002](../../../questions/GQ-0002.yaml).
This study changes no governance rule or existing evaluation.

## Replay

From the repository root with Lean 4.19.0 and Python 3.12 on PATH, run

```sh
bash research/parallax/institutional_capture/check.sh
python -m pytest tests/test_institutional_capture.py -q
```

[Python](calendar_oracle.py) stops the account at first failure and
searches reserves by trial. [Lean](Replay.lean) counts bookings in each
prefix and searches the resulting deficits. All 152,871 rows agreed
byte for byte. [Counts](counts.json) are grid sizes, not population rates.

| Rows | Coverage |
| ---: | --- |
| 151,719 | 17,577 balanced calendars, m = 0 through 8, every reserve from 0 through m, both orientations |
| 1,152 | k = 1 through 8, two assignments of patterns to pairs, four coin combinations per assignment, all days |

Calendar rows give m, big-endian booking bits as an integer, b, then
paired peaks, first failure days (zero if none) and required top-ups.
Docket rows give k, reversal flag, two coins, day, then four bookings
on that day, four quota totals and four first failure days. Of the
calendar rows, 34,902 fail in the original orientation and 17,992 fail
in both. The two assignments have identical one-day laws on all 144
tested days across the eight horizons.

[H-6814](../../../hypotheses/H-6814.yaml) and [PRE-6814](../../../prereg/PRE-6814.yaml)
were committed at a8c5f841d633ba6c78f9bd3fa7efd0f66baf643c before execution.
[RES-6814](../../../results/RES-6814.yaml) reports the completed checks.
[RES-6815](../../../results/RES-6815.yaml) records the preliminary execution
failures and repairs. Codex (GPT-6) authored the model, proofs and both
implementations at Deep Prasad's request on 2026-12-28. Independent
reproduction remains pending.
