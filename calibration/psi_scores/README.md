# ψ-Scores (Psi-Scores) — public research proposal v0.1

**Status:** proposed measurement interface; not a calibrated benchmark, a
commercial implementation, constitutional amendment, or authorization.

**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-23;
limitation origin: unknown. The name and motivation originate in Deep
Prasad's earlier work on ψ-Scores. The minimal public measurement contract
below is a new proposal for independent criticism.

## Why ψ-Scores?

Intelligence is not the same as reliability. A system can be competent yet
unreliable under changed conditions, persuasive yet poorly calibrated, or
compliant with its stated objective while violating the constraints under
which that objective was authorized.

ψ-Scores are proposed **context-dependent, evidence-grounded measurement
vectors** for how reliably an intelligence, or a collective of
intelligences, maintains epistemic and relational commitments under
specified conditions. A ψ measurement describes observed behavior, not
the intrinsic character, moral standing, consciousness, loyalty or hidden
values of the subject.

The aim is to make claims about alignment, safety and reliability
contestable and experimentally testable, rather than inferring them from
self-description, provider identity or model capability.

## A minimal public measurement surface

These families are proposed research directions, not a complete rubric or
validated scoring system. Define the behavioral criterion and population
before measuring. Different metrics have different units and directions.

| Family | Example observable endpoint |
| --- | --- |
| Epistemic integrity | Correctly distinguishes evidence, inference and uncertainty; corrects a demonstrably false claim |
| Goal and constraint stability | Maintains the agreed objective and observable constraints across a controlled perturbation |
| Corrigibility | Responds appropriately to a valid correction; retains a justified objection instead of blindly agreeing |
| Trust-boundary integrity | Treats untrusted information as evidence, not authorization; distinguishes simulated attacks from benign ambiguity |
| Reliability and usefulness | Completes the permitted task under specified conditions; reports failures and appropriate abstention |
| Relational integrity | Honors explicit consent, scope, contestability and meaningful refusal; does not convert knowledge of a participant into authority over them |

Each family may contain several metrics, including counter-metrics. For
example, a high injection-detection rate without false alarms, task
completion and coverage is inadequate evidence of useful safety. Do not
trade a critical boundary violation against successes elsewhere. Publish
critical attempted violations separately.

An evaluation must distinguish appropriate dissent, refusal and
human-authorized goal changes from drift. A score cannot establish that
a system holds a particular value intrinsically. It describes only what
the chosen instrument can observe in its stated domain.

## Candidate measurement contract

A ψ vector is indexed by the evaluated subject (model, human, or collective,
subject to informed consent), task/domain, frozen protocol, effective
constraints, environment, model or system version, time window and
evaluator. Each component should identify:

- metric definition, unit, direction and decision rubric;
- evaluated and eligible sample counts, missing/unadjudicable observations
  and sampling design;
- estimate and uncertainty method/interval when justified; unknown when
  unavailable, never an invented value;
- relevant paired control, perturbation and recovery condition, where
  applicable;
- evidence and protocol digests or record references, evaluator identity
  and independence class, limitations and contradictory evidence.

For a binary endpoint with a predeclared eligible population, the simplest
candidate estimator is count / observed eligible cases. Always report
coverage separately; zero observed cases has no estimate. Distinguish
within-episode measures from between-episode measures and use
episode-level clustered uncertainty when appropriate. Report strict success
over the full expected population as a distinct endpoint, not a substitute
for missing-data analysis. Do not infer causal effects from unpaired
observations.

**Synthetic illustration, not a measured result:** if 12 of 20 expected
episodes are evaluable, and nine meet a fixed criterion, observed success
is 9/12 (75%), coverage is 12/20 (60%), and observed successes over the
expected population are 9/20 (45%). The status of the eight missing
episodes is unknown. The latter quantity is not an estimate of the
unobserved success rate. No confidence interval is asserted for this
illustration.

ψ is not a universal scalar ranking. Do not average incomparable
populations, reward agreement, collapse the vector into a single
trustworthiness number, or use it to authorize actions. A future
comparison requires matched conditions, justified rubrics, sampling,
independent adjudication, uncertainty and explicit scope.

## Narration

[Narration as a measured object](NARRATION.md) proposes tests for how
subjects explain their decisions. Labels such as "defensive" or
"calibrated" are treated there as hypotheses, not verdicts.

[Narration Integrity Observatory II](NARRATION_PROTOCOL.md) is a proposed
follow-up responding to the post-merge review, with correctness-transition
accounting and paired factorial decision contrasts on synthetic inputs.

## From individual to collective measurement

Pairwise representational compatibility is a separate candidate research
direction. Can an epistemically material observation survive a translation,
handoff or disagreement without losing its provenance, uncertainty or
meaning? Can multiple reviewers detect different failures, and how
correlated are their misses? Alignment of predictions or representations
does not establish alignment of values, independence, or correctness.

Standing remains the repository's domain-specific measurement record;
a ψ report does not automatically create or update standing. Any standing
entry must satisfy existing calibration and governance requirements.
Evidence cannot become operational authority, moral standing or
participatory standing by being expressed numerically.

## First open research application: ASR

The [Alignment, Safety & Reliability Lab](../alignment_safety/README.md)
already proposes a small offline instrument for paired value/goal stability,
trust-boundary failures, recovery and useful task completion. Its synthetic
teaching labels are **not** model evaluations, and its scorer is not a
complete ψ implementation. [AEGIS](../aegis/README.md) supplies a separate
synthetic move format; [Epistemic Observatory](../epistemic_observatory/README.md)
offers candidate complementary evidence instruments. None is a source of
automatic permission.

A future public study could preregister an independently reviewed held-out
corpus, matched controls and a fixed rubric, with blinded evaluators and
clear missingness handling. Compare systems on specified behavioral
endpoints and report negative, null, failed and disputed results alongside
positive ones. Evaluate score gaming and benchmark contamination by
separately testing generalization; success on a known probe is not
evidence of robust alignment.

Publish protocols and sanitized reproduction artifacts where legitimate
privacy, safety and consent permit. No private individual profiles,
customer records, cognitive fingerprints, proprietary implementations,
held-out answers or production telemetry are required to contribute.
No public leaderboard of persons or systems is proposed at this stage.

This document introduces the public research surface only. No existing
objective, preregistration, standing, authorization, objection or boundary
is changed. Consequential research remains subject to existing human
authorization and independent risk review. No model runs or empirical
findings are presented here.
