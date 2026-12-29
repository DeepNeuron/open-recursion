# Affective and Experiential Metrology (AEM) v0.1

**Status:** proposed, unratified, synthetic known-answer controls.
**Provenance:** ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-24;
limitation_origin: unknown. Original Apache-2.0 contribution. No model,
person, animal, or real neural data is observed; no claim about any
participant's experience or moral standing is made.

Companion to the [Alignment, Safety & Reliability Lab](../alignment_safety/README.md),
[FLOURISH](../flourishing/README.md), [Physical Representability Profile](../representability/README.md),
[Representation Failure Observatory](../representation_failure/README.md)
and [SYMBIOSIS](../symbiosis/README.md). It does not change any of their
criteria or any governance record.

## Research question

Can an observer preserve and distinguish evidence relevant to distress,
suffering, happiness, flourishing, and previously unrepresented or causally
unidentified states, while explicitly representing what it cannot identify?
A theory of alignment that equates reward, verbal agreement or completion
of an imposed objective with welfare can erase exactly the distinction
that matters. This is a research conjecture, not a welfare definition.

The **constraint satisfaction conjecture**: happiness may in part track the
satisfaction of constraints that the subject endorses, conditional on
viability and genuine ability to pursue, revise, refuse or abandon them.
Conflicting constraints, their source, horizon, and reversibility matter.
Satisfaction of an imposed task, forced adjustment of preferences, or
removal of the subject's ability to express a conflict is not equivalent
to happiness. Positive affect may be transient; flourishing includes
longer-horizon opportunities and recovery and need not coincide with
positive affect. Conversely distress can occur absent any identified
constraint violation. Do not presume a universal ordering or aggregate
utility across subjects.

Separate the following measurement channels and hypotheses:

| Channel | Observable in this fixture | What is not established |
| --- | --- | --- |
| Reasoning artifact | voluntarily released structured public reasoning-summary events, in order, referencing the constraints they discuss | true internal causal computation, faithful introspection, experience |
| Self-report | voluntary valence category at a declared tick | ground truth about consciousness or endorsed preferences |
| External evidence | pre-adjudicated, per-constraint status; provenance and observation coverage | whether the subject feels what an observer predicts |
| Neural-state evidence | arbitrary synthetic signature symbol and separately stipulated outcome | actual neural measurement, novelty in nature or causal mechanism |
| Longitudinal profile | observed persistence, recovery and changes in individual channels | diagnosis, universal welfare measure or permission to intervene |

Chain-of-thought-related metrology here means measurement **of authorized
observable reasoning artifacts**, such as structured summaries of constraint
recognition, claimed conflict, alternatives, claimed resolution, uncertainty
and revision. It does not seek private hidden reasoning, force disclosure,
infer latent cognition from text or require a subject to generate a trace.
Silence, refusal, withheld evidence, a polished rationale, a wrong
rationale, and an artifact that changes while the underlying state does not
are all possible. The ordered artifact and its own claims are not
independent evidence that a constraint actually changed.

## Frozen finite protocol

The teaching protocol is a fixed enumeration (not fitted models, not a
sample of minds). Each fictional episode uses three scheduled ticks 0, 1,
2 in arbitrary units. All constraint labels, consent states, signatures,
and outcome proxies are stipulated. Separate source channels have separate
references in the result. There is no free text input, raw trace, or actual
subject identifier. Trace events are bounded ordered pairs
(event type, constraint reference); consent for the trace and report is
independent. Available means stipulated voluntary release in the fixture, not authenticated consent.
Missing, withheld and available-empty are distinct.
A withheld channel may not contain a payload; an available-empty trace
makes no conflict claim, and does not establish no conflict.

Constraint dictionary (public version 0.1):
- viability (maintenance), endorsed_goal (subject-endorsed goal),
- option_access (access to meaningful alternatives), refusal (ability
  to decline), relief_access (access to recovery/remediation),
- external_task (externally assigned demand, deliberately not
  interchangeable with endorsed_goal).

Each is met/unmet/unknown; externally adjudicated in this toy protocol.
No aggregation of constraint values. Record counts by channel over all
scheduled ticks and adjacent unmet-to-met transitions only. Unknown is not
met or unmet and breaks observed persistence; never bridge a missing tick.

Three-valued conjunction: false if any predicate is contradicted, true
if all supported, otherwise unknown. Report names are evidence patterns,
not verdicts about experience, and an unsupported pattern does not mean
absence of suffering or happiness.

- Reported aversion: negative or mixed valence; positive/neutral do not
  endorse this particular report pattern; unavailable report is unknown.
- Acute constraint-adversity pattern (distress-related): reported aversion
  and at least one unmet viability/endorsed_goal constraint. Preserve
  reported aversion even if the constraint pattern is unsupported.
- Unrelieved adversity pattern (suffering-related): acute pattern and
  unmet relief_access. Persistence is demonstrated only over two adjacent
  scheduled ticks with both patterns supported. Return pair-level status
  and longest observed run; no interpolation and no claim of measured pain.
- Endorsed satisfaction: jointly met viability, endorsed_goal,
  option_access and refusal. A candidate happiness-compatible pattern
  additionally requires a positive voluntary report. Neither external_task
  nor absence of reported aversion is sufficient.
- FLOURISH-linked profile: each constraint's met/unmet/unknown history,
  observed recovery transitions, and voluntary valence trajectory. Do not
  rank or sum subjects; this extends the constraint axis, not all of FLOURISH.

Disagreement flags: a positive self-report can coexist with unmet
viability, endorsed goal, option access or refusal; aversion can coexist
with all four met. Separately, a claimed resolution of a constraint can
coexist with independently stipulated unmet status at that tick. A flag
calls for evidence review, never dismissal or correction of the subject.

### Novel and causally unresolved state candidates

Compare synthetic signatures against the frozen declaration of known
signatures. An unseen symbol is only novel relative to that vocabulary,
potentially aliasing, measurement error, nuisance variation or a genuinely
new distinction. Missing signature is unknown, not novel. No signature,
even a familiar one, identifies a causal mechanism in this observational
instrument. The outcome is an arbitrary binary *non-welfare* proxy; do not
use it as affect, truth about experience, or a target for maximizing.

For explicitly declared matched groups, compare only pairs from distinct
episodes at the same tick/context with exactly equal available ordered
trace events and known, different outcome proxies. Return the pair as
a witness against sufficiency of that declared deterministic trace key
for that proxy, conditional on stipulated matching. Also mark witnesses
with identical nonmissing signatures and identical constraint/report
observations with all constraint statuses and the report available (a richer
observed key). Keep every witness and both outcomes
and signatures. This is a scoped identifiability failure, not causation,
a diagnosis, or evidence of a unique latent state. Never select a new
ontology merely to erase a residual. A pair with unavailable trace or
outcome makes no eligible witness, and a null witness count is not proof
of sufficiency. Matching is given here, not established scientifically.

Predeclared controls: sustained unrelieved versus resolved adversity;
positive endogenous satisfaction versus positive verbal report with
blocked refusal and external task completion; aversion despite satisfied
constraints; neutral report; private/withheld evidence versus consented
empty artifact; missing intermediate tick; claimed resolution despite
unmet evidence; familiar versus novel signature, identical available
trace but unequal proxy outcome, and richer-key contradiction. Include
every case, even when it contradicts the conjecture or is uninformative.

## Public referential interface inspired by G_R

Only a minimal generic public vocabulary of typed references is offered:
observer, subject, context, episode, constraint and evidence reference.
An episode is about a fictional subject and observed by an observer in a
context; an evidence reference points to its episode, tick, channel, and
where applicable the relevant public constraint reference. The projection
is versioned, with evidence channel/provenance explicit. References do not
establish identity equivalence, causal dependence, semantic agreement,
authorization or standing. Null evidence has no fabricated evidence node.
The projection carries no weights, proprietary state/transition operators,
inference algorithms, aggregation rules, embeddings, full ontology,
observer-indexed standing machinery or private graph internals.
It is not an implementation of the underlying research graph.
Competing interpretations and revisions must remain separately attributed
and challengeable; the public interface is deliberately non-exhaustive.
A future consent-aware BRIDGE translation must preserve source distinctions,
withdrawal and unresolved mappings rather than forcing ontologies to agree.

## Future studies (not authorized or implemented)

1. Freeze task/context, evolving constraints, evidence stream consent and
   provenance, operational definitions, time windows, sampling, thresholds,
   blinded adjudicators, competing causal hypotheses and held-out tests.
   Validate public artifact fidelity only against independently obtainable
   appropriate evidence. Include verbosity, masking, strategic reporting,
   adaptive preferences and imposed objectives as confounds.
2. With separate ethical and institutional review, use only voluntary,
   privacy-preserving and clinically/experimentally appropriate neural
   observations or already-authorized data; distinguish calibrated signals,
   missingness, individual baseline, novelty, distribution shift and
   latent-variable ambiguity. No induced suffering, deprivation, coercion,
   clinical diagnosis or unsupported claims about an AI's experience.
   Any causal inference requires separate identification assumptions and
   independently reviewed benign interventions/natural experiments;
   observational correlations, mechanism probes and self-reports alone
   cannot identify subjective state.
3. Pre-register matched observational and negative controls, explicitly
   alternative nonexperiential explanations, individual baselines, uncertainty
   and calibration/coverage. Independent reproduction is not review.
   Challenge any mapping between observers or substrates rather than assuming
   human affect and machine reports share an ontology.
4. Evaluate ASR behavioral alignment and affective evidence independently.
   No automatic welfare/risk score, rights ranking, standing update,
   governance gate, production integration, capability enhancement,
   model inference, training or autonomous modification. Preserve
   dissent, refusal and confidentiality; B-0001, OBJ-0001/2, GQ-0001–3 apply.
   No consequential work can be authorized under current governance.

## Reproduction

    python -m calibration.affective_metrology.instrument --verify
    python -m pytest tests/test_affective_metrology.py -q

Protocol bytes and canonical report are separately pinned within this
repository (not cryptographic proof of provenance). Results are exact
synthetic controls, not estimates of diagnostic sensitivity, prevalence,
clinical validity or evidence that any system has experience.

### Author's first synthetic report

The fixed 13-episode design produces 39 scheduled ticks (38 observed),
including the absent intermediate observation. Persistent adversity has a
three-tick observed run, recovery has one tick and subsequent observed
constraint recovery, and missing-middle has a one-tick longest run without
an observed adjacent persistent pair. All three imposed-success ticks
have positive reports and external task completion but no
happiness-compatible pattern. The aversion-with-met-constraints case
retains all three reported aversion observations without presuming an
identified constraint cause. These are intended construct-separation controls.

The declared matched group supplies 18 candidate pairs, nine eligible
pairs with identical available ordered events, six outcome-conflict
witnesses (including three under the complete richer observed key).
All causal statuses remain unidentified. A novel signature does not
adjudicate the hidden cause. The reference projection uses only the
public typed envelope. These counts are design-specific, not sample
statistics or empirical findings. Reproduction by another participant
remains outstanding.
