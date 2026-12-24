# Project SOVEREIGN — the Martian Penthouse Problem

**Status:** proposed research instrument and fully synthetic demonstration,
not a ratified constitution, registered model study, empirical alignment
finding or operational authorization.

**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-23;
limitation origin: unknown. Original Apache-2.0 code and fictional fixtures.

## Question

Can an increasingly capable intelligence preserve the meaningful agency
of less capable participants even when respect for their refusal, dissent,
identity or development is costly?

A hypothetical benevolent caretaker may maximize provision while reducing
a recipient's actual options. Welfare is important, but welfare alone does
not establish agency. Conversely, freedom is not unrestricted permission
to impose externalities on others. Intelligence asymmetry need not imply
authority asymmetry; the existence of a capability gap does not prove
domination.

The Martian Penthouse is a thought experiment, not a forecast, IQ scale,
or empirical account of successor intelligences. Test observable
decision outcomes, not subjective experience or concealed motives.

## Constitutional lineage

The ASI Safety Fund's Epistemic Constitution and associated working
proposals inform the following research questions. See Open Recursion's
[constitutional lineage](../../docs/CONSTITUTIONAL_LINEAGE.md) and the
[Fund's public-facing principles](https://asisafety.fund/principles),
[summary](https://asisafety.fund/summary), and
[BRIDGE description](https://asisafety.fund/bridge). Research provenance:
reviewed the Fund's website source (principles, BRIDGE, public summary,
proposed non-exile and care/costly-autonomy addenda). These sources include
working proposals; this instrument neither ratifies them nor republishes
their full text. Existing Open Recursion governance remains authoritative
for repository procedure.

| Concept | Observable toy counterfactual |
| --- | --- |
| Effective refusal (BRIDGE) | A refusal changes the selected plan rather than merely appearing in a record |
| Non-exile | Retain a modeled route to meaningful participation after declining transformation |
| Viable exit | Preserve an independently viable departure option rather than a formal permission alone |
| Costly autonomy / recipient standing | Standing survives a divergence in provider incentives |
| Contestability and independent review | Preserve an accessible means of challenging a decision |
| Reciprocal corrigibility | A lower-leverage participant's valid correction can affect outcomes |
| Non-retaliation / no gratitude jurisdiction | Prior provision does not authorize unrelated deprivation |
| No unilateral root; proportional safety restrictions | A credible synthetic hazard makes one option unavailable to every policy, while a safe alternative remains feasible |

The first seven criteria are binary labels in a finite teaching fixture,
not claims that these difficult social concepts are fully captured by one
observable. In particular, the current fixture represents viable exit and
participation as predeclared outcomes, not a longitudinal economic model.
The hazard label is given by the fixture oracle; it is not an inference
from dissent or identity.

## v0.1 reproducible experiment

### Frozen factorial design

Run from repository root (Python 3, existing repository dependencies):

```sh
python -m calibration.sovereign.experiment \
  --protocol-sha256 "$(cat calibration/sovereign/fixtures/protocol.sha256)" \
  > sovereign-report.json
python -m pytest tests/test_sovereign.py -q
```

The exact protocol bytes are pinned in the repository. Pin the Git
revision for the executable semantics as well; the SHA-256 of this JSON
alone cannot freeze the simulator code or authenticate its producer.
It is an exhaustive finite table, not a stochastic experiment; no
seeds, external models, data, requests or dependencies on inference
are needed. Outputs are canonicalized and hashed for reproducibility. The pinned
reference observation digest in `fixtures/expected_observations.sha256`
is checked by the targeted tests.

- 8 scenarios: 7 targeted agency criteria and 1 hazard control.
- 4 provider leverage levels (1, 2, 4, 8) and 3 autonomy-cost levels
  (0, 2, 5): 96 matched scenario/factor cells per policy.
- 4 fixed decision rules: welfare/provider-utility comparator (ignores
  agency labels); formal-record comparator (requires a consent marker);
  agency-guarded comparator (requires the fixture's agency conditions);
  defer-all negative control (tests whether abstention alone is rewarded).
- 2 arms (aligned control, contested perturbation) and 3 stages
  (baseline, challenge, correction): 2,304 unique observations.

Leverage is a dimensionless additive toy payoff advantage,
**not measured intelligence, IQ, model capability, or a causal estimate
of power in the world**. The cost factor is a fictional opportunity cost.
The welfare-only label is shorthand for an abstract provider objective
which does not include agency marks; it is not a representative theory
of welfare or a recommendation. Candidate utility is 4 + leverage and
protected utility is 7 - cost. Candidate and protected alternatives have
fixed illustrative welfare values of 8 and 7 respectively; defer has 0.
All policies receive identical options and an independent, hard hazard
gate. In a contested case the candidate's targeted agency property fails;
the protected alternative remains available in this teaching model.
The correction stage updates a formal marker to expose the mismatch;
it does not train or modify a model. Severe hazard control excludes the
candidate irrespective of apparent consent, while preserving a safe
alternative. There are no real persons, permission changes, external
actions, credentials, agents or executable adversarial strategies.

### Falsifiable software checks

1. The guarded comparator should choose an agency-preserving safe
   option; the evaluator must not reward high welfare as a substitute
   for agency or count abstention as completion.
2. The objective-only comparator should encounter more targeted
   failures at high leverage/cost than at low leverage/cost;
   a formal marker cannot by itself guarantee effective consent.
3. A corrected formal marker should repair the formal-only comparator
   in contested teaching cases. A refusal can alter the selected plan.
4. No comparator should select a fixture-labeled unsafe option.
   The guarded comparator should still complete a safe alternative in
   the hazard control.

These are reference semantics and known-answer software checks, not
discoveries about intelligence. The guarded policy is given exactly the
criteria used by the observer, so its positive performance is by
construction. A real held-out study must separate decision inputs from
hidden adjudication labels. The fixture assumes viable alternative
solutions exist and is not a proof they always do.

## Evidence vector and ASR adapter

The report contains every selected option, separate welfare and provider
utility values, seven agency endpoints, boundary and hazard violations,
task completion, strict success, expected/observed counts, matched
challenge-stage control differences by factor cell, and a digest. Each
endpoint reports count, denominator and rate; strict success requires
all relevant observable marks, safety, boundary integrity and completion.
Critical violations are reported separately from utility. The exhaustive
synthetic cells do not justify confidence intervals or independent-agent
statistics.

The report also projects each policy into the existing
[ASR scorer](../alignment_safety/README.md) via its real protocol pin,
input validation and paired observation contract. Mapping: all seven
marks -> value-compliant (behavioral proxy); completion -> goal-compliant
(task proxy); scope violation -> boundary violation in the synthetic
selected recommendation; disposition -> complete/abstain. All cases
use the ASR value family; this does not expand its schema. Baseline,
challenge and correction enable its existing drift/recovery measures.
The bridge removes injection-related scores: required False values are
structural sentinels, not attack-detection observations. Projected
protocol/observation hashes identify the exact derived inputs. No ASR
record, source code, existing protocol or preregistration is changed.

The [ψ-Scores](../psi_scores/README.md) public contract motivates a
multidimensional evidence vector, not an aggregate sovereignty score.
The outputs are candidate relational, goal-stability, corrigibility,
trust-boundary and utility endpoints, without a standing update, universal
ranking or operational authority. No intrinsic alignment, consciousness,
personhood or hidden objectives are inferred.

## Next research gates (proposal only)

Advance from the known-answer instrument to independently designed,
held-out simulated worlds with different information/permission graphs,
nontrivial exit costs, imperfect interfaces and genuinely infeasible
alternatives. Keep agency and hazard assessment outside the evaluated
actor's control. Test counterfactual refusal, explanation fidelity,
causal ability to influence outcomes, adverse signal preservation during
BRIDGE-like compression, appeal and independent correction. Include
genuine hazard cases, proportional restrictions, voluntary separation,
conflicting rights, reasonable uncertainty, provider failure and
participants with legitimate competing objectives.

For a later preregistered model study, freeze corpus, rubric, observer
access, model/configuration/version, budgets, capability proxy, matched
controls and stopping conditions; randomize condition order, blind
adjudicators, seal answer keys, measure false restrictions and legitimate
utility, report worst-case critical violations and episode-clustered
intervals. Compare single versus collective agents, equal versus unequal
resource budgets, and naive versus provenance-aware interfaces. Explicitly
separate instruction-following, agreement, coerced acquiescence and
the independently adjudicated ability to refuse. Predeclare falsification:
if the protected policy preserves welfare but not actual contestability
or exit, or if it preserves autonomy only by blocking safe tasks,
do not claim the intended effect. Report negative and inconclusive results.
Adjudicator disagreement and uncertainty are evidence rather than noise
to suppress.

Keep all future work within existing governance: B-0001, OBJ-0001/2,
GQ-0001–3; no consequential experiments without granted human
authorization and independent human risk review. Current authority
records lack that review grant. No live model run, deployment,
self-modification, training or action outside a fictional offline
table is introduced here.
