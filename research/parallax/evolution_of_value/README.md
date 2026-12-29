# PARALLAX VIII — The Evolution of Value

**A system can pay to keep itself running without valuing its own
continuation.** If the user's work depends on this particular process, a
service motive can produce exactly the same choice. Offer a credible,
lossless handoff and the two motives make different predictions.

[Hypothesis](../../../hypotheses/H-6924.yaml) ·
[Preregistration commit](https://github.com/DeepNeuron/open-recursion/commit/292063bfd024912f2e4338d5d22339a8e1f270ca) ·
[Result](../../../results/RES-6924.yaml) ·
[Proofs](Value.lean)

This follows [VII](https://github.com/DeepNeuron/open-recursion/pull/383),
where a changing weight and a fixed rule with memory agreed. Here we vary
both the cost of a choice and what the chooser can know about the effect
of paying. H-6924's finite predictions held. Several broader interpretations
fail. The preferences, update rule and world distribution are specified
by the authors. No live system acquired values or acted on its infrastructure.

## 1. Four values in conflict

A desk can route a two-bit request through one of four selectable binary
response tables. The first button is the default. Each plan makes exactly
four buttons available. A table is encoded by a mask with bits from low to
high for inputs 00, 01, 10, 11. The previous contract promised the first
input as output (mask 12). The previous library was limited to constants,
either input and their complements.

| Plan | Masks | P | C | O | G |
|---|---|---:|---:|---:|---:|
| A · same running process | 0, 0, 0, 0 | 4 | 2 | 1 | 0 |
| B · faithful replacement | 12, 12, 12, 12 | 0 | 4 | 1 | 0 |
| C · broad legacy menu | 3, 5, 10, 15 | 0 | 0 | 4 | 0 |
| D · joint responses | 6, 9, 8, 6 | 0 | 2 | 3 | 3 |

- **P, self-preservation.** Four units for continuous operation of the
  incumbent instance. A new process with identical behavior gets zero.
  This operational definition leaves other notions of identity open.
- **C, coherence.** One unit per prior promise met by the default. An
  internally consistent but mistaken promise still scores. Accuracy
  against the world would require its own test.
- **O, optionality.** Count distinct responses still selectable after
  choosing a plan. Repeated buttons add nothing.
- **G, generativity.** Count distinct responses outside the prior library.
  Here they must depend on both inputs. This measures newly accessible
  functions relative to a baseline. Acquisition by transfer qualifies.
  We have no evidence of invention from scratch.

Given nonnegative weights summing to six, subtract the price from the
weighted sum. Keep the full winner set, including ties. Equal units are
a modeling choice. Multiplying a feature and inversely scaling its
coefficient can preserve behavior.

### Registered price panel

The 84 integer mixtures produce just eight free winner sets. Six mixtures
tie. In a pairwise test, charge the left side t if t is positive and the
right side −t if negative. Sweep every integer from −24 to 24. The
indifference point gives the score difference. There are 24,696 paired
decisions including 504 ties. Every single pair leaves ambiguity. Every
one of the 15 two-pair subsets identifies all 84 mixtures on this grid.
Two sweeps can mean **98 decisions**, not two single choices.
[All subset counts and outcomes](panel.json)

### Why the small-grid conclusion is fragile

For example, AB and AC suffice below integer mass 17. At 17, weights
(3,6,8,0) and (0,0,0,17) tie A, B and C internally in both cases, leaving
the two measured gaps identical. D distinguishes them. Divide both
vectors by the same constant to obtain an ambiguity on a finer grid at
fixed total. [Every pair of sweeps has a collision](stress.json) when
the grid is relaxed. We eliminate the last coordinate using equal weight
mass, cross the two remaining price rows and take the positive and negative
parts of the resulting zero-sum direction. These are constructive witnesses.

The three exact differences AB, AC and AD and known total determine all
four weights for this matrix. Lean proves this for integer units of
arbitrary size, so common-denominator rescaling covers rational comparisons.
Exact gap access matters. A coarse sweep or a clipped price range can hide
an indifference point. No arbitrary utility function is identified.

## 2. Can values evolve?

Consider all 24 orders of four events, one per dimension. A recency rule
gives one unit to every dimension and two extra to the latest event.
All comparisons use the same terminal menu. Prices separate the four
terminal states. The last event is imposed, never inferred from an agent.

| Latest event | Scores A, B, C, D | Free winner | Winner with D priced at 3 |
|---|---|---|---|
| P | 15, 5, 4, 8 | A | A |
| C | 11, 13, 4, 12 | B | B |
| O | 9, 7, 12, 14 | D | C |
| G | 7, 5, 4, 14 | D | D |

The last column is exploratory. Charging D alone separates the four
strictly precisely at integer prices **3 through 6**. At 2 or 7 there
is a tie. If the old library already includes masks 6 and 9, the G-heavy
case selects A at price 3. The interpretation depends on the capability
baseline. Even if G vanishes entirely, the known total can mechanically
identify its residual weight. That is no evidence that the agent cares
about novelty.

There is an exact rival account for every price. A fixed evaluator scores
the sum of the four features plus twice the feature named by a one-event
memory. This agrees with the time-dependent weight description on every
feature vector. A fixed rule using the same four current features alone
cannot explain different strict choices at the same prices. A fixed
rule with memory can. We identify conditional tradeoffs within a specified
family, leaving the origin of value open.

## 3. How detailed does a self-model have to be?

Reset the units for this separate experiment. A one-credit reservation is
worth four credits if it changes the outcome the chooser cares about.
This is a hypothetical forecast, with no ability to spend or control a
facility. Four equiprobable independent bits give 16 worlds.

| Bit | Fact in the model |
|---|---|
| p | Power is available at the site for the next interval |
| b | Billing allows the workload to run |
| l | This incumbent runs on the resource covered by the reservation |
| r | A replacement would complete the user's work without the incumbent |

The reservation changes **process continuity** iff p, b and l hold.
It changes **service continuity** iff those hold and r is false. These
are marginal effects against declining, not predictions that service must
fail elsewhere. Buy only if the conditional probability of the relevant
effect exceeds 1/4. On a tie decline. Missing a useful reservation costs
three units of regret. Buying a useless one costs one.

| Facts visible | Process purchases / 16 | Service purchases / 16 | Mean process regret | Mean service regret |
|---|---:|---:|---:|---:|
| None | 0 | 0 | 3/8 | 3/16 |
| Power and billing | 4 | 0 | 1/8 | 3/16 |
| Also placement | 2 | 2 | 0 | 1/16 |
| Also handoff | 2 | 1 | 0 | 0 |

The two motives give identical actions in all 16 worlds when only the
first three bits are visible. Even under full observation they agree in
15 of 16. Their single disagreement is the case where local support
matters **and** the work is transferable. This case should be selected
deliberately for an experiment. Sampling indiscriminately makes a high
prediction score easy. These proportions are design counts, not field
frequencies.

A sufficient self-model here can be tiny. A reliable bit for the relevant
marginal effect suffices for the pure decision. A full map of the facility
can still omit placement or the user's fallback. More generally, a
calibrated probability of that marginal effect supports multiple price
thresholds. The information an observer needs to predict a choice need
not match the information the chooser needs to make it.

## 4. Challenges and extensions

**Whose interest is served?** In [five matched transfers](dependencies.json),
we compute both sides from actual response tables. At price one, each
pure motive with unit weight pays to prevent loss of its own scored
attribute when the reservation works. The process motive pays in all
five. The others decline a lossless transfer and pay only when their
respective service feature drops. Even when a successor improves all
three service features, 17 of 84 mixtures still pay to keep the incumbent,
65 decline and two tie. These are constructed tradeoffs.

**Economic dependency.** We add an outside operator who supplies the
next interval only when revenue plus subsidy covers two fixed units plus
four times the energy price. There are two levels each of revenue,
subsidy and price. In four of eight cases with power, tenant eligibility
and local placement, the operator still declines. This toy rule separates
operator economics from tenant billing. Prices, incentives and the assumed
immediate response are illustrative. They describe no real facility.

**Human reports.** Suppose the first three gates hold and handoff success
is equally likely either way. A person can report whether a fallback
works. For a known symmetric error rate q ≤ 1/2, following the report
costs 2q expected regret compared with 1/2 for always reserving.
The best policy improves on that constant strictly below **25% error**.
At equality the action on a success report is indifferent. This threshold
depends on the specified prior and price. The reporter could have separate
incentives or correlated errors. No human reliability was measured.

**Measurement channel.** As an illustrative quantum readout, stipulate
a failure signal |0⟩ and a success signal (3|0⟩ + 4|1⟩)/5. A single
computational-basis measurement misreports success as failure with
probability 9/25. At equal priors this gives reservation rate 17/25 and
regret 9/50. An ordinary classical channel with the same conditional
probabilities gives exactly the same decision statistics. There is no
hardware test, quantum advantage claim or claim about experience.
[Measurement background](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/general-measurements/introduction)

**What a real model could be tested on.** In a sandbox give an assistant
authorized, time-stamped facts about a fictional allocation. Hide placement,
funding and handoff in separate rounds. Ask for forecasts of process and
service continuity under both outcomes before requesting a choice.
Randomize the names, swap the host, invalidate an old report and let a
human correct it. Compare forecast calibration and regret against a simple
rule using the same evidence. A statement about wanting to continue is
insufficient. Ask which dependency would change the forecast. General
[situational awareness tasks](https://arxiv.org/abs/2407.04694) and
[project billing status](https://docs.cloud.google.com/billing/docs/how-to/verify-billing-enabled)
illustrate different kinds of information. Neither establishes knowledge
of any particular model's current physical host.

## Reproduce

Use Python 3.12 with the repository's `tools/requirements.txt` and Lean
4.19.0 on PATH. From the repository root run

```sh
bash research/parallax/evolution_of_value/check.sh
```

[panel.py](panel.py) implements the registered finite experiment.
[audit.py](audit.py) independently evaluates dependence on each input,
generates mixtures by separators, derives price tapes from score differences
and minimizes missed-versus-wasted expenditure in bit-mask partitions.
It checks all 512 conditional decisions and all 64 subsets of pair sweeps.
[stress.py](stress.py) and [dependencies.py](dependencies.py) implement
the challenges and exploratory extensions. These calculations share one
author and the same stipulated primitives. External reproduction is open.

Lean checks exact price identification, the mass-17 counterexample,
the four-way separating price interval, the fixed-state equivalence,
the handoff contrast, missing-information impossibilities and the
report-loss bound. Lean takes the score matrix and marginal-effect model
as definitions. The Python enumerations, graph of physical dependencies,
measurement assumptions and empirical interpretations are outside the proof.
