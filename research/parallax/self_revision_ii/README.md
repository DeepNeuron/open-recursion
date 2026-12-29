# PARALLAX — The Geometry of Self-Revision II

**Which predictions can we carry into a new measurement system?**

[Part I](../self_revision/) asked which bits an agent could safely change
when their meanings stayed fixed. Here the names themselves are uncertain.
We separate two questions.

1. Does an old numerical prediction still match the evidence under every
   possible interpretation of the new instrument?
2. Can we give one procedure for measuring that same quantity on future
   inputs, before we know which interpretation is right?

We require both for reuse of a currently correct prediction. We treat
“deserves to survive” as an evidential question about a stated quantity.
The value of continuing to track it is a separate judgment.

[Hypothesis](../../../hypotheses/H-6985.yaml) ·
[Registration before enumeration](https://github.com/DeepNeuron/open-recursion/commit/00988bfea295d5cdf5d345a8619afe8209e994a6) ·
[Report](../../../results/RES-6985.yaml)

## A broken forecast with a surviving total

An old model predicts counts of **10, 10, 20, 22** on channels A through D.
The new instrument reports **11, 11, 19, 21**. Its first two slots measure
A and B in unknown order. The last two measure C and D in unknown order.
These are the only uncertainties. None of the four individual predictions
is right under any admissible wiring.

| Old quantity | Forecast | Current value | Can measure again? | Verdict |
|---|---:|---:|---|---|
| A+B+C+D | 62 | 62 | Yes | Keep the prediction for this observation |
| A−B | 0 | 0 | No | Record the agreement, recover the labels |
| A+B | 20 | 22 | Yes | Revise the prediction, keep measuring |
| C−D | −2 | −2 or +2 | No | Withhold judgment pending calibration |

For A−B, a future event in the first slot requires +1 under one wiring and
−1 under another. Both wirings give exactly the same raw observation. Even
an arbitrary deterministic decoder fails on one of them. Repeating the
present tied reading supplies no missing label.

### What to measure next

Marking one **named** channel reveals its slot. The marker is a separate
calibration experiment and contributes nothing to the reported counts.

| Evidence | Currently correct | Measurable again | Both |
|---|---:|---:|---:|
| No markers | 2 | 2 | 1 |
| Mark A or B | 2 | 3 | 2 |
| Mark C or D | 3 | 3 | 2 |
| Mark one from each pair | 3 | 4 | 3 |

Entries are dimensions of rational vector spaces of weights. Both answers
to a marker give the indicated dimensions, though the actual spaces can
differ. A marker on C or D alone identifies exactly which predictions are
true now. A and B tie, so their order cannot affect today's values.
To measure **all** those quantities again, we also need A or B. No single
choice works in the worst case. All four cross-pair panels suffice.

Which old claims *might* hold, which ones *must* hold, and knowing the
complete set in the actual world are different tasks. Computing the
guaranteed subset from the declared possibilities requires no probes.

## General criterion

Let p be an old prediction by named channel, y the current counts by slot
and F a nonempty set of possible slot-to-channel bijections. The old
quantity has weights v and forecast v·p. Under wiring f its observed value
is the sum of y[j] times v[f(j)]. Future data can include a single event
at any slot. The actual wiring must be in F and stay fixed.

Connect old channels whenever they can occupy the same slot under two
possible wirings. Take connected components. Every slot belongs to exactly
one component through its possible names.

**A prediction is true on the evidence and measurable again exactly when**

1. the weights are constant within each component, and
2. the weighted sum of component changes is zero. A component's change is
   its current slot total minus its old predicted channel total.

Necessity of the first condition follows by testing a single event. Equality
of weights propagates along paths. For sufficiency, use the component
weight on each slot. This decoder works for every stream of events.
The second condition now checks current agreement using any one wiring.
Eliminating possibilities by reliable calibration preserves every already
certified quantity. Adding a new observation can falsify it.

With c components the measurable space has dimension c. Intersecting it
with the current equation gives dimension c if all component changes vanish,
otherwise c−1. Independently, the dimension of current agreement is n minus
the rank of the vectors of observed minus predicted counts in old order.
Rational coefficients can be scaled to integers by clearing denominators.

In the example, the possible changes are (1,1,−1,−1) and (1,1,1,−3).
Writing weights as (a,b,c,d), current agreement gives c=d and a+b=2c.
Future measurement gives a=b and c=d. Together they force a=b=c=d.
Only multiples of the total meet both criteria.

## The strongest objection

**A retrospective fit is cheap.** With two readable groups and changes
x and y, weights (y,−x) always fit. If both changes vanish, every pair of
weights fits. The existence of a surviving combination alone gives no
evidence for a physical conservation law.

Add one event in slot one. The component changes become +3 and −2.
The ordinary total fails at 63 instead of 62. The dimension of the joint
space stays one, but its direction changes to (2,2,3,3). Picking that
direction after seeing the data cannot rescue the original forecast.
A scientific test would fix the quantity first and evaluate it on fresh
observations. Even a perfect decoder only measures a quantity. It cannot
guarantee tomorrow's value.

Other controls in [report.json](report.json) include the following.

- Excluding the C/D swap certifies C−D as −2. If that excluded swap is
  real, the error is four. The guarantee depends on adequate coverage.
- With the wiring known, all four coordinates are measurable and a
  three-dimensional space agrees now.
- With readings (9,11,19,23) both pair totals agree. Every measurable
  quantity then fits, so subtracting one dimension unconditionally fails.

## Exhaustive checks and limits

We take every family of one through four distinct permutations of four
channels. This gives 12,950 families, **a bounded census** of the possible
subsets of 24 permutations. Every permutation preserves total count, so
all families include the total as a correct measurable quantity for the
registered readings. In 11,648 families the current and measurable spaces
are both exactly that line. In 274 families both have dimension two but
intersect in only one dimension. Equal dimensions can hide different
answers. The complete histogram is in the report.

[The primary calculation](survival.py) merges possible names, computes
changes and minimizes the worst remaining probe depth. [The audit](audit.py)
generates inverse assignments, compares slot coefficients and evaluates
all 81 weights in {−1,0,1}⁴ per family. It checks full dimensions by a
second integer elimination on the simultaneous equations and enumerates
fixed probe panels. The two implementations share an author. Independent
reproduction is still open.

[Lean 4.19.0](Survival.lean) proves the criterion for event streams,
preservation under restriction, the paired equations, optimal probe bounds
and the post hoc obstruction over integers. The general dimension count
uses the linear argument above. The finite census runs in Python.

This is a restricted model of a paradigm shift. It assumes stable
referents and additive observables behind an unknown relabeling. It does
not settle changes in causal mechanisms, genuinely new referents, noisy
observation, ethical priority or the behavior of a trained intelligence.

From the repository root with Python 3.12 and Lean 4.19.0 Std, run

```sh
python -m pip install -r tools/requirements.txt
bash research/parallax/self_revision_ii/check.sh
```
