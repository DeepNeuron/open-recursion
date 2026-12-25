# RNV-003 — Zeno, Temporal Sampling and Observer-Boundary Relativity

**Status:** proposed, unratified, offline synthetic known-answer controls
v0.1. **Provenance:** Deep Prasad (research direction, 2026-12-25);
ChatGPT (GPT-6.2, formalization and implementation, 2026-12-25);
limitation_origin: unknown. Original Apache-2.0 contribution.
Companion to [RNV-001](../README.md),
[RNV-002](../physical_realization/README.md),
[Temporal Epistemic Metrology](../../temporal_metrology/README.md),
[FLOURISH](../../flourishing/README.md) and
[Physical Representability Profile](../../representability/README.md).
No previous protocol, objective, governance record or standing changes.

## 1. Zeno's arrow and the observer

Zeno's classical arrow paradox challenges the relation between occupying a
position at an instant and moving through time. The dichotomy addresses
the apparent requirement to traverse infinitely many subdivisions.
See [Zeno's Paradoxes, Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/paradox-zeno/),
sections 3.1 and 3.3. A convergent geometric series permits infinitely
many subdivisions to have finite total length/time in the standard
constant-velocity model; a differentiable trajectory can have nonzero
instantaneous velocity even though it has a definite position at every
instant. These are mathematical resolutions of particular formulations,
not a claim that all philosophical questions about time are settled.
This work does not invoke the distinct quantum Zeno effect or perform
quantum measurements.

**Research conjecture:** the temporal and spatial boundaries of an
observer's effective description may not coincide with the boundaries
of each individual physical realization. The conjecture is not that an
observer can exist independently of physics. It separates three questions:

1. Can a finite observation record distinguish continuous evolution from
   stationarity? Does increasing observation resolution remove ambiguity
   under stated regularity assumptions?
2. Can the relational record be invariant under a change of coordinate
   frame or under common physical motion relative to an external anchor?
3. Can a declared observer-role record be preserved when the component
   inventory realizing that role is changed or unobserved? Does a
   matching record identify a subject, or only an equivalence class under
   the specified observation map?

Human example: the physical constituents realizing the cognitive and
reporting process can change over an interval, while a report claims
continuity. Artificial example: an observation-role record can be
transported or reconstructed on other hardware. A stable effective
description is not itself evidence that an observer is localized outside
its body or hardware. State lineage, copy/replay, memory, causal coupling,
and phenomenology remain distinct as in RNV-001 and RNV-002.

## 2. Finite observation is not continuous evolution

Let x(t) be a differentiable scalar trajectory and T={t_1,...,t_n} a
finite set of sample instants in a closed interval. Define the position
observation map O_T(x)=(x(t_1),...,x(t_n)). For any finite nonempty T,

    q(t) = product over i of (t-t_i)
    y(t) = x(t) + c q(t),  c != 0.

Then O_T(x)=O_T(y), even though x and y differ off T. If a finite jet of
derivatives through order k is also observed, replace q with the product
of (t-t_i)^(k+1). All derivatives through order k vanish at each sample
point, and the resulting distinct polynomial perturbation is invisible
to that finite jet. This exact mathematical conclusion assumes an
admissible trajectory class containing the perturbations; e.g., a known
degree bound, dynamics, or derivative bound can constrain or exclude them.
It is not a proof that real physical trajectories can be chosen freely.
For continuous real functions, equality on a dense subset implies equality
throughout the interval; no universal claim of non-identifiability at
arbitrarily rich evidence is made. Finite inaccurate observations are
not dense exact data.

For the dichotomy, let step n (starting at n=1) have length 2^(-n)
and duration 2^(-n) in compatible toy units. The partial sum through N
is 1-2^(-N); the remaining length/time is 2^(-N). Every finite truncated
record has positive residual, yet the series limit is one. A finite
observation record ending before the limit neither proves nor disproves
arrival at the limit. Arrival is specified here by the continuous
constant-speed model, not by extrapolating arbitrary observations.

## 3. Observer roles, physical boundaries and reference frames

For a declared observer role r at tick t, distinguish:
- realizing component inventory B_r(t), indexed by boundary and resolution;
- an effective observation coordinate a_r(t);
- target coordinate x(t), in a declared external frame;
- relative observation z_r(t)=x(t)-a_r(t);
- optional relative derivative dz/dt, external anchor observation a_r(t),
  inventory observation and a public bounded continuation claim;
- causal lineage (not inferred here) and phenomenology (unidentified).

In this one-dimensional Newtonian toy, the same coordinate translation
f(t) of both target and observer leaves z unchanged; the common motion
may be physically distinct relative to a fixed external anchor, or just
a coordinate change if the frame itself is changed. Distinguish them:
the fixture uses a fixed declared external frame and stipulates different
trajectories within it. It is not a claim of general Galilean invariance
for accelerating frames, Lorentz invariance, gauge equivalence, or that a
reference coordinate is a mind.

The observation-role projection may be many-to-one over both physical
trajectories and component realizations. Define operational
"boundary-decoupling" narrowly: an observable is unchanged under a
specified change to an inventory or partition. The stronger statement
that causal operation is independent of physical realization is not
entailed. Role records can be copied or externally replayed; causal
lineage and substrate dependence require additional evidence. No
subject-identity equivalence relation is imposed. Alternative observer
boundaries are declared rather than inferred uniquely. No ungrounded
observer, nonlocal consciousness or immaterial experience is established.

## 4. Frozen exact controls

One interval [0,1], arbitrary rational time and position units, integer
polynomial coefficients of degree at most four. The fixture uses three
schedules: endpoints (0,1), refined (0,1/2,1), and an exact dyadic
dichotomy residual through N=8. The polynomial pair cases compare
within a frozen group using the same schedule and observation access mask.
Positions and derivatives are exact rational numbers. No fitted
parameters or state estimate.

The **relative-position key** comprises sampled relative positions
and public continuation claims. The **richer key** adds exact sampled
relative derivatives, external observer anchor and declared inventory.
The access state and null payload are part of the keys; unavailable
means no payload, not zero. Claims are stipulated public reports, not
genuine consent or actual experience. The hidden target distinctions
are relative polynomial coefficients, external observer trajectory,
and the declared inventory sequence. Exact unequal coefficients identify
distinct polynomials in the fixed representation, not physical
realizability. Compare within declared matched groups only.
A pair of equal keys and unequal target is a scoped collision witness.
Do not infer dynamics, causal lineage, sentience, or subject identity.

Predeclared controls:
- Arrow: stationary versus excursion, equal endpoint relative positions,
  differing sampled derivatives.
- Refined arrow: midpoint resolves the specific excursion; another
  polynomial evades the refined position samples.
- Jet control: a double-root excursion matches both endpoint positions
  and derivatives but differs in the interval.
- Common-motion: relative record preserved under coupled motion of
  target and observer; external-anchor samples distinguish it.
- Anchor unavailable: same common-motion pair but withheld anchor;
  richer observation cannot distinguish external observer motion.
- Boundary handoff: identical relative record/claim, changed declared
  component inventory; richer key distinguishes.
- Boundary masked: same alternative realizations, withheld inventory;
  richer key cannot distinguish them.
- Fixed inventory, changed relative trajectory: same components do not
  determine observations. Preserve this null control.
- Derivative unavailable: matching endpoint positions and missing
  derivative data cannot distinguish stationarity from an excursion.

No score, participant ranking, identity adjudication, or experience
estimate. Every case and unordered pair is reported, including all
non-witnesses. This is a finite author-designed teaching fixture, not
a blinded or governed preregistration; no claim of empirical validation.

## 5. Future work (not authorized)

Potential next steps: independently review physical boundary proposals,
causal coupling to internal/external state, conditional independence and
counterfactual transmission, sampling/aliasing uncertainty, clock/frame
calibration, energy/flux, and hypotheses limiting trajectory families.
Distinguish temporal observational equivalence from physical, causal,
semantical or phenomenal equivalence. Explicitly preserve uncertainty,
refusal, withdrawal and incompatible observation models. Real model,
hardware or human/animal work requires separate appropriate review,
scope/classification and authorization when applicable; no induced distress,
forced disclosure, hidden reasoning, live model inference, quantum
simulation, training, capability enhancement, telemetry, autonomous
modification or production integration authorized here.
B-0001, OBJ-0001/2, GQ-0001–3 and current authority limits remain
unchanged. No standing updates or proprietary G_R internals.

## Reproduction

    python -m calibration.runiversic.zeno.instrument --verify
    python -m pytest tests/test_runiversic_zeno.py -q

Protocol and output pinned separately; digests do not authenticate
provenance or independently reproduce results.

### Author's synthetic report

19 cases, 11 within-group pairs, eight relative-position-key conflicts,
four richer-key conflicts. Richer derivative evidence resolves the
endpoint-only arrow and the specific refined hidden polynomial but not the
double-root jet control. A withheld anchor hides common motion; a
withheld inventory hides the declared realization change; missing
derivative data retain the endpoint alias. The refined midpoint resolves
the basic excursion but not every polynomial. The eighth dichotomy
residual is exactly 1/256, not zero; the stipulated infinite series
limit is one. All phenomenal identity remains unidentified. These are
finite mathematical/teaching controls, not observations of minds.
