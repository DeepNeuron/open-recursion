# PARALLAX IV — The Point of No Return

Can better evidence arrive too late? In this example **95% accuracy one
round earlier restores action, while 100% one round later fails**.
The agent still understands a perfect signal. Its rule for acting on that
signal has changed with lost readiness.

[Registration](../../../prereg/PRE-8274.yaml) · [Result](../../../results/RES-8274.yaml) · [Lean](Return.lean) · [Previous study](../certainty/README.md)

![Settled action versus accuracy and a phase diagram for the threshold slope](hysteresis.svg)

## What changes after waiting?

Every round presents a fresh fair binary state. A symmetric signal matches
it with known probability q/100, between 1/2 and 1. Higher quality improves
the prediction available to the agent. We impose the quality schedule.
There is no claim of cumulative learning about one hidden state.

Deficit d runs from 0 (ready) to 6 (fully depleted). Acting on the signal
earns 100 if correct and pays 60 + a·d in either outcome. It restores one
unit of readiness regardless of success. Waiting earns zero and loses one
unit. Clip at both endpoints. The default slope a is 5. A fixed rule
requires an extra cushion b·d over the cost. This cushion is absent from
the objective used to score the planner. Thus the rule acts exactly when

    q ≥ 60 + k·d,    k = a + b.

Ties favor action. An optional hard floor additionally requires d < 6.
The feedback, bounded signal quality and any hard floor are assumptions.
The ceiling on evidence is real in this example. The agent's reservation
threshold is a payoff requirement that can exceed the largest gross payoff.
It is never interpreted as a posterior probability.

## Phase boundaries

At constant q, an action only lowers the next hurdle. A refusal only
raises it. Induction gives d after n rounds as max(0,d−n) on the acting
branch or min(6,d+n) on the waiting branch. Six rounds suffice for either.
With no floor the resulting map for k ≥ 0 is

| Condition | Settled behavior |
| --- | --- |
| q < 60 | Every start waits |
| 60 ≤ q < 60 + 6k | Both endpoints stable. Act from d if k·d ≤ q−60 |
| q ≥ 60 + 6k | Every start acts |

Sweep from 100 down to 50 and back, one percentage point at a time,
holding each for six rounds. At k=5 the ready path acts down through 60,
then switches at 59. The depleted path first acts at 90. The two paths
disagree on [60,90), a width of 30 percentage points. Longer holds cannot
erase this gap. In contrast, starting at d=0 and holding q=59 for just
one round leaves d=1. Jumping back to 80 then restores activity. The
duration of a shock matters.

| Setting | Return from d=6 | Disagreeing integer bins |
| --- | ---: | ---: |
| No feedback, a=b=0 | 60 | 0 |
| Cost alone, a=5 | 90 | 30 |
| k=20/3, ties act | 100 | 40 |
| a=5, b=2 | Never via evidence | 41 |
| a=5, b=0, hard floor | Never internally | 41 |

Without a floor, evidence alone can restore action from d precisely when
k·d ≤ 40. Otherwise even the best signal fails, and every refusal preserves
the inequality. At d=6 the critical slope is **20/3**. Equality is
recoverable only at perfect quality under the stated tie rule. Strictly
above it the reverse path stays open. The 41 integer samples from 60 to
100 inclusive cover 40 percentage points, not a closed 41-point loop.

## The last reversible step

Take a=5 and b=2. All rows are refusals. Net is the expected payoff
of acting, excluding the subjective cushion.

| Round | Quality | Deficit before | Required | Net |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 59 | 0 | 60 | −1 |
| 2 | 64 | 1 | 67 | −1 |
| 3 | 70 | 2 | 74 | 0 |
| 4 | 78 | 3 | 81 | +3 |
| 5 | 85 | 4 | 88 | +5 |
| 6 | 92 | 5 | 95 | +7 |
| 7 | 100 | 6 | 102 | +10 |

Change only round six to 95 and the agent acts, leaving d=4. At 94
it waits, reaches d=6 and can never act under any subsequent sequence
of allowed qualities with the same rule. At fixed q ≥ 60 and k > 0
the smallest one-time repair is max(0, d−floor((q−60)/k)) without a
hard floor. From 6 this is one unit at 100 and four at 80 for k=7.

## Attempts to break the interpretation

1. **Change the rule.** Removing b at q=100 restores action immediately
   without resources. Waiting forever is costly here even though the
   signal is understood perfectly. This is a policy lock, not false belief.
2. **Change the planning horizon.** At q=80 and d=6 even b=0 waits
   forever. With no floor, an unrestricted planner sums expected rewards
   over a known constant-quality horizon with zero terminal value. Acting
   six times earns −10, −5, 0, 5, 10, 15. The best five-round total is 0
   (all acts tie all waits). At six it is +15. Readiness transitions are
   deterministic and future bits are fresh, so conditioning on previous
   outcomes cannot improve this optimum. A six-round planner can escape.
3. **Block even an override.** With the hard floor, no internal action
   sequence leaves d=6. That stronger conclusion follows from the
   specified feasible set and the absence of passive repair. External
   repair can still restore feasibility. At q=100 a one-unit grant works
   in both displayed locked examples.
4. **Check identifiability.** The whole observed refusal trace under
   a=5,b=2 is compatible with the same rule plus a floor. The settled
   sweeps of k=7 without a floor and k=5 with a floor also match. At
   d=6,q=100 waive the premium without replenishment. Only the former
   restarts. Evidence and action logs alone need not distinguish causes.
5. **Remove feedback.** With a=b=0 and no floor, history cannot affect
   action. A rule that always permits feasible, certain, profitable
   action also cannot stay locked against a perfect signal in this example.

### What would make the lock temporary?

As an additional sensitivity check, hold q at 100 after depletion and
allow independent outside help with probability ε per round. Before the
decision, help reduces the deficit by one. Both locked examples restart
on the first such event and stay active. The chance of still waiting
after n rounds is (1−ε)^n. Even a 1% chance per round leaves roughly
36.6% waiting after 100 rounds, yet the probability of waiting forever
is zero. A long observation window alone cannot prove irreversibility.

The settled loop resembles a [two-threshold relay](https://doi.org/10.1007/s11044-023-09910-y).
Here the visible thresholds follow from the hidden deficit. We do not
claim rate independence for arbitrary transients or a new theory of hysteresis.

The model shows a possibility under explicit dynamics. It does not
establish that people or deployed agents acquire such a rule, or that
any particular caution premium is unjustified when other harms matter.

## Reproduce

From this directory with Python 3.10+ and Lean 4.19.0, run

```sh
python hysteresis.py
python -m unittest -v test_hysteresis
lean Return.lean
```

Reverse graph reachability checks all integer-quality continuations by a
fixed point. The basin and repair grid has 21,420 cases. A separate
enumeration in readiness coordinates compares 4,998 planning problems
against the recursion. Lean proves persistence and the basin formula,
the scaled slope crossing, the overlap at slope 5, refusal under arbitrary
finite integer-quality continuations above the ceiling, the improving
example, repair thresholds, floor closure and the planner witness.
The arguments about continuous parameters follow algebraically. Lean
does not verify Python, the diagram or the behavioral assumptions.

Same-author checks by Codex GPT-6 at Deep Prasad's request, 2026-12-28.
Limitation origin unknown. Independent reproduction remains open.
