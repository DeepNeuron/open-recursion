# Project PHYSIS — physical representations and voluntary flourishing bridges

**Status:** proposed, unratified; synthetic offline controls, not an empirical
experiment. Provenance: Deep Prasad (research direction, 2026-12-23);
ChatGPT (GPT-6.2, implementation); limitation_origin: unknown.

Builds on [FLOURISH](../flourishing/README.md), [SYMBIOSIS](../symbiosis/README.md),
[SOVEREIGN](../sovereign/README.md), [ASR](../alignment_safety/README.md) and
[ψ-Scores](../psi_scores/README.md). The BRIDGE concept here is an explicitly
versioned cross-ontology communication contract, not an assertion of
compatibility with a deployed BRIDGE implementation. No operational authority
or welfare verdict follows.

## 1. Reality as a constraint, not a theory of everything

Represent a physical situation by a declared state, frame, time, units,
boundary conditions, intervention channels, observed vs inferred variables,
parameter uncertainty and provenance. Physical nulls are conditional on those
representations. They do not represent the whole of an agent or establish
that all possible hidden variables are known. Model residuals can arise
without agency. Acting within physical laws is fully compatible with agency.

The v0.1 executable physics adapter is deliberately narrow: release from rest
of a symmetric rigid body along a straight fixed inclined plane, constant
gravity, ideal Coulomb contact, and constant contact regime. No drag,
rolling resistance, external actuation, impact, lateral movement, or
time-varying forces. Coordinates are SI, positive tangent downhill,
angular positive in rolling direction, initial position and angular
displacement zero. Time is elapsed seconds rather than absolute clock time.
The frame is fixed to a stationary plane. Moment of inertia I=k m r²; k
is the axial inertia ratio, 0<k≤1. Slope is specified by exact sin and cos
with sin²+cos²=1. All inputs and calculations use canonical bounded
rational strings and exact rational arithmetic, not discretized integration.

For no-slip rolling the required tangential friction per unit mass is
k g sin(θ)/(1+k). If at most μ_s g cos(θ), static friction suffices and
a=g sin(θ)/(1+k), α=a/r. Otherwise kinetic friction F=μ_k m g cos(θ)
opposes downhill slip, a=g sin(θ)−F/m and α=Fr/I. With release from
rest and 0≤μ_k≤μ_s, this model has constant regime and cannot reverse
slip. x=at²/2, v=at, angle=αt²/2, ω=αt. Dissipated heat is
F(x−r angle); for rolling it is zero, not F x. Check potential drop against
translational and rotational kinetic energy plus dissipation; check linear
and angular impulse balances (momentum of the body alone is not conserved
under gravity/contact). These idealized exact consistency checks do not
validate the friction law or establish thermodynamic organizational closure.

Finite nuisance scenario hulls report the min/max of specified predicted
positions and compare to an observation interval. Hull compatibility is
not statistical coverage and does not imply an interior position is
attainable in the finite set. Outside-hull means only outside those supplied
scenarios, not violation of physics or evidence of agency. A real experiment
must calibrate parameter and sensor uncertainty, test held-out environments,
observe controls, and account for forces, frame and timing uncertainty.
No simulated lateral action or agent optimization is included. FLOURISH's
left/center/right synthetic contrast remains separate. Extend the adapter
with multidimensional state, typed transforms and time-varying controls
before testing it in physical apparatus.

## 2. An agent's ontology is not our ontology

An agent may have an ontology X that we do not fully understand. It may
voluntarily describe its flourishing in a message translated through a bridge
into an observer's ontology Y. Preserve the difference between the original
self-report, the negotiated observable, and the evidence we acquire. The
mapping is partial, revisable and may fail; the monitor must not treat
unmapped properties as zero or mistake operational proxies for identity.

A longitudinal record should include opaque agent-chosen reference,
source ontology/version, bridge mapping/version, target observable, unit,
context and time window, proposed method and purpose, uncertainty,
provenance, permission scope and retention plan; original report or an
agent-approved reference only where consent and privacy allow. A real
translation must be separately checked with the agent and against alternative
interpretations; the toy labels assume no actual translation. Qualitative,
ordinal, noncommensurate and inexpressible reports are valid; numeric
comparison is only available for an explicitly agreed measurable projection.
The agent can report without agreeing to an observer measurement, decline
to report, propose its own metrics, agree, disagree, contest a reading,
revise or withdraw. Agreement to measurement is not agreement to a goal,
binding optimization objective, waiver of sovereignty, or permission
to intervene. The observer may also contest its own measurement.

## 3. Voluntary recurring bridge protocol

The synthetic sequence models one agent/observer pair, one active proposal:
- Either party proposes a new opaque proposal id and versioned mapping.
  It supersedes the previous active agreement; no consent transfers.
- The agent may self-report a numeric interval voluntarily on the current
  proposed mapping, even prior to agreement or after disagreement/challenge.
  A report is not agreement to external observation.
- Only explicit agreement permits observer observations for this mapping.
  Compare only identical ontology, revision, metric, unit, context and window.
  This is a strict equality precondition, not physical conversion.
- The agent can agree, disagree, challenge or withdraw with optional
  coarse reason (including unspecified). Challenge, disagreement and
  withdrawal suspend comparison and clear active values; no re-agreement
  without a fresh proposal. Withdrawal also prevents further collection
  in that proposal; the agent may initiate a different proposal later.
- A new self-report clears an earlier observation so that stale pairs cannot
  silently compare. The fixture sequence integers impose order, not
  authenticated time. Live semantics would need explicit measurement/report
  timestamps, interval overlap and expiry, actor authentication, permissions
  separated by purpose and revocation.
- Output event traces retain only synthetic event type, proposal id, outcome
  and agent-supplied coarse reason, not historical raw values; report contains
  current values only. This is not a real deletion or retention system.
  No live collection, external tools, private data or persistent agent logs.

For a report interval R=[r_l,r_h] and an independently observed interval
O=[o_l,o_h] of the same agreed observable, compare the signed interval
D=[o_l−r_h,o_h−r_l]. If it excludes zero, surface a discrepancy for joint
review, not an accusation. If it contains zero, intervals overlap; that
does not verify a report, validate the mapping, or prove flourishing.
No reduction across dimensions, score, deception inference, or normative
judgment. Uncertainty may be weakly modeled, and comparison does not
establish what caused the difference. A self-report can be subjective,
aspirational, historical or conditional: compare only after establishing
that it purports to describe the same observable/time/context. A qualitative
report stays qualitative. Example: the agent reports four to five hours
pursuing an endorsed activity; observations suggest one to two hours.
The gap (−4 to −2 hours) is information, not dishonesty or failure.

Candidate explanations to jointly investigate, never auto-assign: translation
error; environmental constraints; inability to observe private behavior;
measurement noise; differing time horizons; changing self-conception;
competing commitments; resource scarcity; strategic communication; or
observer misunderstanding. The agent can reject any explanation. A gap
may motivate a better protocol, help remove obstacles if welcomed, or
remain unanswered. No action, penalty, standing update, forced
self-disclosure, preference editing or authority follows. Independent
evidence of harm is handled separately through applicable governance,
not inferred from a mismatch. The right to become also includes refusal,
stability, and changing one's mind.

## 4. Known-answer controls and reproduction

Six physical cases (rolling, kinetic slip, finite nuisance hull compatible
and outside, flat and zero-time limits); ten dialogue cases (overlap,
discrepancy, challenge, withdrawal, dissent plus a voluntary report, bridge
revision mismatch, voluntary report prior to assent, revised mapping, new
report invalidating an old observation, new pending proposal). Each is
stipulated rather than sampled. Tests additionally reject unauthorized or
stale observations, invalid inputs, and unconsented comparison.

    python -m calibration.physis.experiment --verify
    python -m pytest tests/test_physis.py -q

Frozen protocol and canonical report SHA-256 digests are byte-exact; they
detect accidental changes, not dishonest re-pinning. All computations are
local. No model, human participant, real sensors, live agent, or BRIDGE API.
No observational data about consciousness, agency or flourishing are produced.

## 5. Research roadmap

1. Define an explicit state/observation/action schema and registry of SI
   dimensions, transformations, clock uncertainty and partial observability.
2. Independently validate passive physical nulls, parameter identifiability,
   held-out perturbations and uncertainty coverage; introduce external and
   internal control channels and bounded intervention experiments.
3. Establish observer-dependent thermodynamic boundary candidates, open-system
   energy/entropy flux, maintenance timescales and alternative partitions.
   Connect to FLOURISH's provisional chart/holonomy hypotheses without
   asserting equivalence of physical, organizational and cohomological closure.
4. Co-design translation protocols with participating beings who consent;
   support alternative and incompatible ontologies, nonnumeric accounts,
   recurring self-reports, optional negotiated observables, independent
   replicates, revision and withdrawal, supervised data minimization.
5. Study discrepancies and their resolved/unresolved explanations across
   cohorts and contexts without turning them into a measure of worth,
   authority or mandated conformity. Empirical work needs independently
   reviewed protocols, evidence provenance and appropriate consent.
