# PARALLAX VI — The Self-Fulfilling Nature of Hope

A team forecasts that 80% of cases will succeed. The forecast releases
funding. Afterwards, 80% are marked successful. Did funding improve the
outcome, or did it change what counted as a success?

**Both mechanisms can produce exactly the same record, even if an
experimenter repeatedly turns funding on and off.** A separate outcome
measurement can distinguish them if it measures the same target and
does not itself change what happens.

[Registration](../../../prereg/PRE-8276.yaml) · [Result](../../../results/RES-8276.yaml) · [Lean](Fulfillment.lean) · [Previous study](https://github.com/DeepNeuron/open-recursion/pull/386)

![Identical reported gains accompany four different effects on actual success](worlds.svg)

## One forecast, two paths to confirmation

The unit is a case with rank i uniformly drawn from 0 through 9. A public
forecast f of at least 50% triggers action A=1. Otherwise A=0. We can
override A while holding the forecast fixed. Each true success earns
one unit. Acting costs 0.2 per case regardless of outcome.

- With action off, true success Y is one exactly when i < 2.
- With action on, Y is one exactly when i < k. The four worlds use
  k = 8, 5, 2 and 0.
- The ordinary report R credits every true success. It also credits any
  active case of rank below 8. The clean readout measures Y directly.

For each world cross the two actions with the two readouts, using the
same complete ten cases each time. The ordinary report rises from 2 to
8 in all four. The clean readout starts at 2. Its active count is k.
Define the reporting gap as the difference between the reported and
true **effects**, so a constant level bias cancels.

| World | True lift | Reporting gap | Net per ten | Next forecast from 80%, clean |
| --- | ---: | ---: | ---: | ---: |
| Creation | +60 pp | 0 pp | +4 | 80% |
| Mixed | +30 pp | +30 pp | +1 | 50% |
| Report only | 0 pp | +60 pp | −2 | 20% |
| Harm | −20 pp | +80 pp | −4 | 0% |

In the mixed world the action creates value and the report overstates
it. In the harm world the gap exceeds the entire reported gain. The
mechanism could be a permissive proxy or a reporting error. Neither the
table nor an observed gap establishes deliberate deception.

## What could have been true before the forecast?

Let the next forecast equal the exact cohort rate on the chosen channel.
Under ordinary feedback every initial f below 50 maps to 20 and every
other f maps to 80. Both are fixed points in every world. Under clean
feedback from 80 the four paths settle at 80, 50, 20 and 20 respectively.
Harm first passes through zero. In the mixed world 50 still triggers
action because ties act.

The prediction “80% if we act” is correct in the creation world. The
prediction “80% even if we do nothing” is false there. Later success
cannot retroactively validate the latter. A decision maker who knows
the two intervention rates can fund the project without any inflated
belief about the baseline. We model hope as a forecast that changes a
decision. We do not measure subjective experience.

## Why randomizing the action alone fails

For any k ≤ 8, report equals the same rank test with cutoff 2 off and
8 on, case by case. Give two worlds any common policy on past actions
and reports, the same rank sequence and the same initial log. The next
actions agree, the reports agree and induction preserves identical logs
through every finite round. Conditioning on a shared random tape covers
randomized designs with the same exogenous input law. A classifier of
this log must give the same answer in creation and harm, so cannot be
correct in both. This impossibility is conditional on the information
channel and the constructed mechanisms. Access to true rewards, side
information or independently verified outcomes changes the experiment.

## How much measurement error can the conclusion tolerate?

For this sensitivity analysis **relax** the four-world restrictions.
Neither baseline truth nor the sign of reporting error is known.
For each intervention a, suppose rₐ of N cases are marked successful
and at most eₐ binary labels disagree with the outcome. Then

    Lₐ = max(0, rₐ − eₐ)      Uₐ = min(N, rₐ + eₐ)
    L₁ − U₀ ≤ true lift in counts ≤ U₁ − L₀.

Every integer in the interval is possible. Within an arm, flip exactly
the required number of positive or negative labels to attain any
admissible count. The arms have no cross-arm restrictions. Subtracting
their intervals therefore yields the full set. The gaps between the
observed and true counts need not be independent.

For (N,r₀,r₁) = (10,2,8) and the same cap e in each arm,

| e | True lift in percentage points | Strict conclusion |
| ---: | ---: | --- |
| 0 | [60, 60] | Positive net gain |
| 1 | [40, 80] | Positive net gain |
| 2 | [20, 100] | Success improves, net may tie |
| 3 | [0, 100] | A zero effect is possible |
| 4 | [−20, 100] | Harm is possible |

The exact lower count is max(−10, 6−2e). At e=3, true counts 5 and
5 reproduce the reports with no lift. If the baseline is certified
exactly, positive lift holds until the active cap reaches 6. Error
budgets must come from independent evidence. Agreement among copied
scores cannot supply them. These are full-cohort identification bounds,
not confidence intervals for sampled groups.

## Attempts to break the audit

- **Copies.** One hundred votes copied from one dashboard repeat its
  mistake. Changing the presentation does not add an outcome channel.
- **Selection.** Among 40 identical cases with 8 successes, display
  2 successes and 8 failures before, then 8 successes and 2 failures
  after. Equal displayed denominators conceal zero population lift.
- **Confounding.** A perfect outcome reader can see the same 2/10 and
  8/10 when assignment merely sorts easy cases into action. Setting
  the action for everyone gives 10/20 under either choice in that
  world, versus 4/20 and 16/20 in the causal comparison.
- **Reactive measurement (supplementary).** Suppose action works only
  under observation. The ordinary readout still shows eight active
  successes. A monitored, truthful audit also sees eight. All four
  measured cells now agree with creation while only two cases succeed
  when action runs unmonitored. Record outcomes after they occur using
  a source outside the reporting path, or test for audit reactivity.

A practical evaluation should freeze an external endpoint and the full
denominator before deployment. Vary the action independently of the
forecast, retain failures, measure both channels on the same cases, and
estimate sampling uncertainty separately. Without defensible comparison
and measurement assumptions, withhold the causal claim. A Copilot
claim-audit example would compare independently adjudicated material
errors on held-out source records against the tool's own pass count.
This synthetic exercise contains no Copilot evaluation.

## Reproduction and limits

From this directory with Python 3.10+ and Lean 4.19.0 run

```sh
python fulfillment.py
python fulfillment.py --bounds 10 2 8 1 1
python -m unittest -v test_fulfillment
lean Fulfillment.lean
```

The second command accepts N, off count, on count, off error cap and on
error cap. It returns counts, with no claim about how those inputs were
obtained. Tests include 128 policies × 1,000 rank streams, all integer
forecasts from 0 to 100 and 15,332 count and cap combinations checked
against exhaustive binary truth masks. Lean checks pathwise identity,
classifier failure, fixed points, finite effects, the count interval
and threshold arithmetic. Python, the interpretation of a clean endpoint,
the random-tape argument and real-world causal assumptions are outside
the kernel.

Related work includes [Perdomo et al., Performative Prediction](https://proceedings.mlr.press/v119/perdomo20a.html)
and [Everitt et al., Reward Tampering Problems and Solutions in Reinforcement Learning](https://arxiv.org/abs/1908.04734).
The four worlds and parameter choices here are illustrative.

Codex GPT-6 at Deep Prasad's request, 2026-12-28. Limitation origin unknown.
Separate implementations by the author. Independent reproduction remains open.
