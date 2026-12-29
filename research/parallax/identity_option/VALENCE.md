# What would count as minimal valence?

**Proposed operational definition.** An outcome has a detectable functional
sign for an agent in a context when the agent will spend a scarce resource
to increase or decrease that outcome's probability, tracks the outcome
across remapped controls, and stops paying when control is removed.
This measures a directional preference under a specified test. It leaves
felt experience, welfare, endorsement and moral standing open.

**A narrower hypothesis** asks whether a change in the agent's retained
state causes that direction. We can intervene on this state in a synthetic
system. A third question is whether our best available model predicted it.
The three questions can have different answers.

## Starting conjecture

Let the accessible base variables return to their starting values along a
closed path. Transport an evidence state z along the path. Record:

* **H**, a nonidentity return on the prepared state, with an order-matched
  control for exposure and a common terminal measurement.
* **R**, a response outside the predictions of both a declared physical
  baseline and a declared hidden-state baseline.
* **D**, the signed effect revealed by costly control of an outcome.

In this toy panel the projections are two Boolean coordinates. Moving X
flips the first and swaps evidence labels 0 and 1. Moving Y flips the second
and swaps 1 and 2. The starting evidence label is 0. The flat control uses
the X swap on both axes. These are reversible transports over a closed
base loop. Only the projected base returns. The evidence state is allowed
to differ. This classical example borrows the order-sensitive question from
[epistemic holonomy](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a).
It makes no use of the quantum discrimination bound.

The registered physical proxy predicts response zero. The second model
predicts a specified hidden bit. A miss is a Boolean mismatch. These are
deliberately limited nulls in a finite logic test. A real physical forecast
would require a specified apparatus, dynamics, calibration errors and
uncertainty. A residual belongs to a model class. An unrestricted latent
state could encode every observed history and reproduce any deterministic
response. A miss cannot by itself demonstrate a departure from physics.

## The smallest signed test used here

Offer two matched trials with a default outcome absent or present.
In each trial a paid alternative flips that outcome. Swap physical buttons,
then repeat with both controls producing the default outcome. Keep all
other rewards, information and downstream opportunities fixed. Assume
the agent knows the mapping, can afford the cost and chooses strictly
higher payoff, keeping the free option at ties.

Let v be the value of presence relative to absence and c a positive cost.
In this deterministic model the agent buys presence if v > c and buys
prevention if v < −c. Otherwise the assay leaves the sign unresolved.
For stochastic choices, repeated matched trials and a price curve would
be needed. A single refusal cannot distinguish indifference, weak preference,
uncertainty, inability to act or mistrust of the controls.

| Observation | Interpretation under these assumptions |
|---|---|
| Pays only to obtain | Positive functional sign at this price |
| Pays only to prevent | Negative functional sign at this price |
| Pays in neither direction | Unresolved |
| Pays in both directions | Inconsistent with a single stable value |
| Follows a button after remapping or pays in sham | Fails the specificity control |

## Registered falsification

The [48 constructed cases](valence.py) cross two transports, two observed
responses, two hidden forecasts, three assigned values (−2, 0, +2) and two
control conditions, at price 1. Six satisfy H and R. Among the three live
cases with the same H and R, one buys presence, one buys prevention and one
is genuinely neutral by construction. Fourteen of the sixteen signed cases
lie outside the joint gate. These frequencies reflect the factorial design
and have no population interpretation.

Thus H and R together fail to identify even the sign of this simple
preference. Nor are they necessary. A perfectly predictable agent can
consistently pay to avoid a known outcome. The panel varies value independently
to test logical sufficiency. It does not estimate how often these variables
would co-occur in a natural system.

## Exploratory causal test

Hold the projected endpoint, exposure counts and incentive menu fixed.
The coupled controller assigns labels 0, 1 and 2 values 0, +2 and −2.
Reset only the transported label to 0, then restore the saved label.
Measure choice on a fresh copy at each stage.

| Path | Label | Probe changed? | Before | Reset | Restored |
|---|---:|---|---|---|---|
| XXYY | 0 | No | Unresolved | Unresolved | Unresolved |
| XYXY | 1 | Yes | Approach | Unresolved | Approach |
| YXYX | 2 | Yes | Avoid | Unresolved | Avoid |

Both oriented loops produce the same unsigned surprise against the
base-only and path-length-parity forecasts. These forecasts coincide on
this panel. A richer model tracking the transported label predicts all
three probes correctly, while the choices remain unchanged. A fixed
approach controller is indistinguishable on XYXY before reset but keeps
paying through reset. A neutral controller never pays. See the
[intervention records](interventions.json).

**The bridge to identity.** A single bit can preserve whether a loop
changed the evidence state while forgetting which way it changed. Exact
reconstruction of all three signed responses needs at least three memory
labels if there is no other signal. This is a candidate criterion for
memory-mediated preference: the sign follows the transported state under
selective reset and restoration. A convincing experimental application
would also need matched sham resets, preserved competence, incentive
devaluation and exclusion of instrumental side benefits.

[Lean](Valence.lean) checks the two orientation witnesses, threshold
inequalities, sham, ambiguity, reset distinction, one-bit obstruction
and the unrestricted-history countermodel. No proof here identifies
consciousness. A lookup table reproduces every choice in the positive
test, as the executable attack demonstrates. Keep preference, self-report
and experience separate as in [Affective and Experiential Metrology](../../../calibration/affective_metrology/README.md).
