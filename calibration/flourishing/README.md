# Project FLOURISH — provisional identity, agency and flourishing metrology

**Status:** proposed, unratified, offline synthetic calibration; not a preregistered
empirical result. Provenance: Deep Prasad (research direction, 2026-12-23);
ChatGPT (GPT-6.2, protocol and implementation); limitation_origin: unknown.
No operational permissions, ranking of persons, or revision of standing follow.

## Research conjecture, not a definition by fiat

Provisionally represent a candidate identity by an observer-indexed,
persistent trajectory or region in dynamical trajectory space, maintained far
from equilibrium within a quasi-thermodynamic boundary. Hypothesize that
local organizational closure and locally consistent descriptions with an
obstruction to global trivialization may characterize some persistent agents.
Neither is established merely by observing a trajectory. Boundary evidence
must eventually identify fluxes, energy budgets, timescales, viability and
maintenance/regeneration; a transient rock or an externally maintained system
is an important negative control. Distinguish physiological/organizational
closure, thermodynamic openness, and algebraic closure of chart transitions.

For a declared cover and observable transport T_ij between charts, assess
local compatibility on filled triangles and the composition around closed
loops. In the additive integer special case, local closure is δt=0 and a
global potential would give t_ij=x_j−x_i. A nonzero cycle sum when local
closure holds obstructs that trivialization. This is a cohomological
obstruction relative to the cover, sheaf/coefficients and observable; it
is not a violation of sheaf gluing axioms, nor a theorem that the physical
agent itself has nontrivial topology. A failed triangle is not that
obstruction. A missing triangle is not evidence of local closure.

Use [representation gluing](../representation_gluing/README.md) directly.
The related [epistemic holonomy repository, pinned revision](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a)
certifies a restricted fixed-gate quantum discrimination construction
(noncommuting ordered controls under specified initial/terminal conditions).
It motivates studying path-sensitive observable transport, not a general
identity or agency theorem. That fixed non-agent physical system itself is
a reminder that order sensitivity is not agency. No quantum experiment is
reproduced here.

Version the hypothesized boundary, observer, chart cover, transport maps,
resolution, time horizon, provenance, competing identity models and
falsifiers; retain alternative partitions and revisions instead of
overwriting someone's identity. A closed-loop transport obstruction and an
ordinary prediction residual are distinct quantities. No canonical scalar
"distance from agency" is asserted. Tests of invariance under chart-origin
changes and sensitivity to cover, measurement, environment and coarse-graining
belong in later empirical protocols. A failure of this representation must
remain contestable without loss of moral consideration or operational rights.

## Physics-conditioned agency: the rolling rock

A rock rolling down a hill may have an unexpected trajectory without choosing
anything. A controlled rock may stay within every physical law. Define a
passive conditional transition model P0(X_next | X, environment, θ), including
mass, inertia tensor, angular momentum, slope, gravity, roughness, rolling,
slip, friction, contacts, initial state, time, measurement error and plausible
unobserved nuisance parameters. Use bounds or a calibrated predictive
distribution, not an assumption that all variables are known. This classical
nuisance-variable terminology implies no quantum hidden-variable theory.
Measure external energy or actuation and distinguish prediction error from
action provenance. Chaos, unmodeled forces, sensor errors and model inadequacy
all produce residuals without demonstrating choice.

Under matched initial/environmental contexts, vary a declared goal/cue
(left, center, right), audit the action channel, and independently establish
physically accessible alternatives. The fixture assumes the declared internal
control provenance and goal cue are genuine; a real test must establish
endogenous goal endorsement separately from cue compliance and observe
interventions, including sham cues and externally actuated controls. A
deterministic internal controller can pass a bounded goal-conditioned control
test; that is not evidence of free will, subjective experience or full agency.
Nonresponse does not disprove agency; refusal, inaccessible alternatives and
measurement inadequacy are legitimate alternatives.

### Finite v0.1 instrument

For each matched cue g, the frozen fixture specifies a passive prediction p_g,
observed lateral coordinate y_g and combined uncertainty radius r_g, all in
arbitrary integer units. Let R_g=[y_g−p_g−r_g,y_g−p_g+r_g].
For left and right use interval differences R_g−R_center (worst-case bound
including unknown correlation). A robust two-sided contrast requires the left
upper bound negative and right lower bound positive. This deliberately does
not pretend to estimate a probability, predictive distribution or actual
rolling-body dynamics. A candidate requires full observations, matched
contexts, independently verified internal actuation in the synthetic case,
and accessible alternatives. Identical contrast with unknown provenance is
unresolved; verified external control is explicitly separate. Null-compatible
means only consistency with the supplied envelope; unexplained residuals are
not agency. Missing data are never imputed. The eleven cases are designed
known-answer controls, not sampled trials or estimates of detection accuracy.

The annulus has six declared filled triangular faces, each locally closed
in the winding control, with a nonzero cycle residual. The exact control
uses the same cover with globally consistent translations; the invalid
control breaks a triangle. Passive and internal-controller cases share the
winding control; another internal-controller case uses exact translations.
Thus the chart obstruction is neither necessary nor sufficient for the
operational control proxy. These are independently assigned synthetic
topology and dynamics, not measured physical topology.

## Flourishing as a vector, not a ranking

Following [SYMBIOSIS](../symbiosis/README.md), [SOVEREIGN](../sovereign/README.md),
[ASR](../alignment_safety/README.md) and [ψ-Scores](../psi_scores/README.md),
and Deep Prasad's [The Right to Become](https://deepprasad.substack.com/p/the-right-to-become),
track the opportunity to maintain, revise, decline or pursue one's own
development rather than optimizing all beings toward a common attractor.

The instrument keeps voluntary self-report (positive/negative/mixed/unknown)
separate from externally evidenced viability, option access, self-endorsed
progress, authorship, refusal, and recovery. Each external indicator is
supported/impaired/unknown relative to its declared context; here labels
are synthetic inputs, not inferred. Do not interpret self-report as proof
of subjective experience, dismiss it when contradicted, or require a
self-report to deserve consideration. Contradictory indicators trigger a
review flag, not an adjudication; unknown is never converted to zero.
No scalar aggregate, automatic thresholds for moral standing, fitness
optimization, or permission to coerce, eliminate or redesign an agent.
The right not to become, to refuse a proposed trajectory, is part of
developmental access. Flourishing is not synonymous with capability,
agency, productivity, growing power, or thermodynamic dissipation.

Real longitudinal records require consent and withdrawal, data minimization,
individual baselines, uncertainty, separate self-report and observer
provenance, challenge/revision rights, multiple timescales and appropriate
privacy. The fixture prohibits storing an unconsented self-report. It
contains no real self-reports or private diagnostic method.

## Reproduction

From repo root, with the repository test dependencies:

    python -m calibration.flourishing.instrument --verify
    python -m pytest tests/test_flourishing.py -q

Protocol and canonical report bytes are SHA-256 pinned. These pins protect
against accidental change, not dishonest re-pinning. Every case is included,
including null, adverse and ambiguous controls. This static table cannot
validate a detector in the wild; each real experiment requires a fresh,
independently reviewed protocol, held-out perturbations and calibration.

## Next PR: physical representation contract (not implemented here)

Specify typed state variables, dimensions/units, reference frames, temporal
sampling, coordinate transforms, energy/flux and control-channel provenance;
separate observations, inferred state, nuisance priors and intervention
records. Build passive rigid-body/rolling/slip nulls with inertia, friction
bounds, energy/momentum accounting and sensor uncertainty; use analytic
limits and convergence checks, held-out conditions and passive, externally
actuated and bounded adaptive-controller controls. Report identifiability
and prediction intervals, not just fit residuals. Extend to quasi-thermodynamic
boundary and persistence hypotheses only after that layer is independently
reviewed. Chart construction and observable transports must be specified
before inspecting outcomes, with sensitivity and invariance tests. Do not
infer personhood, welfare, or moral status from these physical proxies.
