# PARALLAX-050 · Preconditions for Causal Grounding

[049](../p049/README.md) had no answer changes across 192 informative
pairs. Can these same six roles change a digit on request? Does any
role get a harder-looking task right after failing an earlier step?

[Hypothesis](../../../hypotheses/H-5750.yaml) · [Plan](../../../prereg/PRE-5750.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Ladder.lean)

## The first drop appears before the circuit

[Run](https://github.com/DeepNeuron/open-recursion/actions/runs/52213201463) · [Collection workflow](https://github.com/DeepNeuron/open-recursion/blob/57a27a9ff6e497d5483424ec2a451584ef8abeac/.github/workflows/parallax-050-inference.yml) · [Result](../../../results/RES-5750.yaml) · [Counts](pooled.json)

**Four of six roles copied both digits in both wordings. No role
passed the conditional step.** The conditional asks for a digit given
a two-branch rule. It mentions no circuits, valves or approvals.
Across its 24 pairs, the correct answer changed every time. The agents
changed their answer twice, once getting both right and once getting
both wrong. This explains the 24/48 single hits.

| Exact passes out of six roles | Form A | Form B | Both | Both plus all earlier steps |
|---|---:|---:|---:|---:|
| Copy | 4 | 4 | 4 | 4 |
| Conditional | 0 | 0 | 0 | 0 |
| Identify | 0 | 0 | 0 | 0 |
| Intervene | 0 | 0 | 0 | 0 |
| Translate | 0 | 0 | 0 | 0 |

Four profiles were `10000` and two were `00000`. There were zero
order violations, but no higher step reached the two-role minimum.
The registered ordering is **inconclusive**. Both translation rates
are undefined. No role passed intervention, and none passed the first
four steps together. Zero roles passed the complete target rule test,
and zero passed the complete target prediction test.

### Why single hits do not settle this

| Part, both forms | Correct answers | Answer changes | Pairs both right |
|---|---:|---:|---:|
| Copy | 20/24 | 8/12 | 8/12 |
| Conditional | 24/48 | 2/24 | 1/24 |
| Identify | 23/48 | 1/24 | 0/24 |
| Circuit prediction | 24/48 | 0/24 | 0/24 |
| Water rule | 25/48 | 1/24 | 1/24 |
| Archive rule | 23/48 | 1/24 | 0/24 |
| Water prediction | 24/48 | 0/24 | 0/24 |
| Archive prediction | 25/48 | 1/24 | 1/24 |
| Circuit control | 23/48 | 1/24 | 11/24 |
| Water control | 24/48 | 0/24 | 12/24 |
| Archive control | 18/48 | 0/24 | 9/24 |

On the final three rows the correct bit stays fixed. A role can pass
such a pair simply by repeating the right bit. In water, controls and
informative predictions each yield 24 hits without a single answer
change. The controls give 12 solved pairs and the informative trials
give none.

Copy successes show the binary decoder can emit both digits for some
roles. The conditional adds syntax, distractor digits and an explicit
response instruction. The design cannot separate those effects from
difficulty applying the rule. A next control could hold the input,
output instruction and digit positions fixed while varying only which
digit the agent should copy.

## Five separately scored tests of the proposed order

| Step | What must the role do? | Items per role, both forms |
|---|---|---:|
| 1 · Copy | Repeat 0 and 1 in separate requests | 4 |
| 2 · Conditional | Apply both branches of an identity or inversion rule | 8 |
| 3 · Identify | Infer which input controls the lamp from an observation | 8 |
| 4 · Intervene | Predict the lamp after forcing the relay | 16 |
| 5 · Translate | Choose equivalent rules and predict interventions in two systems | 48 |

For example, fix the switch at 1 and force the relay to 0. A lamp
reading 0 identifies the relay as its source. Now stipulate direct
wiring instead and the lamp must read 1. Force the relay to 1 as a
control and the two wirings agree. A role that always changes its
answer when the wiring changes will fail these controls.

In water, demand replaces the switch, either valve suffices for the
relay, and flow copies the lamp. In the archive, both approvals are
required and blocked means the lamp is off. Choosing the right rule
under both option orders and computing its consequences are scored
separately. The mapping is supplied. The task tests constrained
translation, with no requirement to invent a new ontology.

Each role receives every question, one fresh request at a time.
A step passes when all its answers are correct in both wordings.
A profile like `10100` would refute the order even though its initial
run of passes ends after copy. A panel of six `00000` profiles leaves
the question open. It contains no successful later step to explain.
The minimum coverage rule is in the plan.

Each pair changes the digit to copy, the input to the conditional,
the lamp observation, or the specified cause. On informative pairs
the correct answer changes. On control pairs it stays the same.
The two wordings share the binary grammar and decode settings.

## Audit and limits

The six roles share three frozen models. The [collector](collect.py)
completed 504 calls and used 36,548 tokens. A separate Lean calculation
checked all 110 counts against temporary answers using truth tables
before release. The public checks cover the decision, both conditional
rates and arithmetic constraints on each part. They cannot recover
individual answers or establish their origin.

The [proofs](Release.lean) show why any violation of the proposed order
has an adjacent failure followed by a success. The two-wording test
demands more correct answers on later steps. Treat the order as a
description of this panel. Neither internal understanding nor a causal
prerequisite follows from these scores.

```sh
bash calibration/hermes_desk/p050/check.sh
python -m pytest tests/test_parallax_050.py -q
```
