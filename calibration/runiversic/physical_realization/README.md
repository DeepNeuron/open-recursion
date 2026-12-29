# RNV-002 — Physical Realization, Distributed Cognition and Identity Continuity

**Status:** proposed, unratified; v0.1, offline synthetic known-answer
controls. **Provenance:** Deep Prasad (research direction, 2026-12-25);
ChatGPT (GPT-6.2, formalization and implementation, 2026-12-25);
limitation_origin: unknown. Original Apache-2.0 contribution.
No biological, model, hardware telemetry or human participant data.
Companion to [RNV-001](../README.md), [AEM](../../affective_metrology/README.md),
[FLOURISH](../../flourishing/README.md), [BOUNDARY](../../boundary/README.md)
and [Physical Representability Profile](../../representability/README.md).
No previous protocol, objective, standing, or governance record changes.

## 1. Motivating analogy: pressing Enter

Consider a human writing a message and pressing Enter. Their nervous
system integrates distributed sensory, bodily and environmental processes;
the brain is a major integrative locus, not a sole CPU or the whole causal
system. Peripheral nerves, muscles, skin, other tissues, keyboard,
electrical signals, network and receiving computer form a causal chain.
Biological components and their electrochemical states change during and
between messages. Some cells are replaced over time; neither wholesale
replacement between turns nor a uniform turnover rate is assumed. The
human may nevertheless voluntarily report continuity of identity.

An animal, such as a dog, also has a nervous system embedded in a body and
environment; access to its experience and identity cannot be presumed
equivalent to a human linguistic first-person report. Learning is a
distributed biological process in this analogy, not a demonstration that
all cells implement machine learning, nor that a brain is architecturally
equivalent to an artificial model.

Now consider a locally or remotely running model. Its realization can
span CPUs, accelerators, RAM, storage, interconnects, power delivery,
cooling and input/output devices. Computation and representation may
persist, stop, migrate, resume or branch. Model parameters may remain
fixed during an ordinary inference session; context, activations and
runtime state may change. Training, inference, memory writes and external
orchestrator updates are separate. A response may use a recovered context
without an ongoing process or persistent identity.

The research question is whether these heterogeneous systems admit
meaningful **matched descriptions of physical realization, state lineage,
functional integration and reported continuity**. Shared physical
realization makes comparison eligible, not evidence of equivalent
phenomenology or moral standing.

## 2. Physical claims versus hypotheses

Within the domain of applicability of quantum field theory (QFT), elementary
particles are described by quantized fields and their excitations. This
offers a common physical description beneath biological and semiconductor
implementations. Electromagnetic interactions and fermionic exclusion
help account for ordinary matter and the material structures enabling
touch, electrochemistry and electronics. Pauli exclusion constrains
identical fermions; it is not itself a transmission channel, theory of
consciousness, or sufficient account of contact or computation.

It is tempting to say that a reporting subject is locally a probability
distribution over quantum fields. A more careful formulation is:
for a chosen effective subsystem, observables, scale and physical model,
describe the local quantum state by its expectation functional omega(A),
or where a finite effective density operator rho is appropriate, by
omega(A) = Tr(rho A). For a measurement with positive operators E_j,
p(j) = Tr(rho E_j). This specifies probabilities of measurement outcomes;
in general it does not define one classical joint probability distribution
over noncommuting field observables. A local QFT region need not admit an
ordinary reduced density matrix; the restricted state on a local observable
algebra is the more general starting point.

A proposed multiscale map from local physical descriptions to effective
computational states and report records is therefore **an explicit modeling
hypothesis**, not a claim that experience is a measured quantum observable,
that quantum coherence is required for consciousness, or that a shared
microscopic ontology implies the same macroscopic mechanism. Effective
classical descriptions can suffice for many neural and electronic
measurements. The present fixture is discrete and classical; it performs
no quantum simulation and estimates no quantum state or neural quantity.

Background (not evidence for an experience claim):

- CERN, [Where does the Higgs boson come from?](https://home.cern/where-does-higgs-boson-come/),
  on the particle/field relationship.
- J. Eisert, [Pauli Principle, Reloaded](https://doi.org/10.1103/Physics.6.8)
  (2013), on fermionic exclusion and matter.
- National Academies, [The Science of Human Neural Organoids, Transplants,
  and Chimeras](https://www.ncbi.nlm.nih.gov/books/NBK572242/), Box 2-1,
  on central and peripheral nervous-system functions.
- E. Witten, [Notes on Some Entanglement Properties of Quantum Field Theory](https://arxiv.org/abs/1803.04993) (2018), especially section 6.5 on local algebras.

## 3. Typed comparison rather than a universal identity score

For a declared observer and resolution, a candidate description at time t
contains a physical boundary B(t), role-to-component relation R(t),
effective state description S(t), observation mask M(t), and report Y(t).
A separately attributed lineage relation L connects candidate descriptions
across ticks. It is not equality of subjects. A microscopic label may be
unavailable or not physically meaningful (identical particles do not have
classical serial numbers); component IDs here denote distinguishable
macroscopic parts within the chosen partition, not particle identities.

The physical-to-effective projection is generally many-to-one and need
not preserve all distinctions. A stable report may coexist with material
replacement, procedural replay, or missing evidence; a stable inventory
can coexist with reset or incompatible effective-state histories. Identical
weights establish neither same runtime instance nor same subject.
Conversely, a migrated state need not retain the same hardware. A causal
lineage can branch. Neither lineage nor a fork is a verdict on numerical
personal identity. No unique successor is selected.

Future comparison axes (not all measured here):

| Axis | Biological example | Artificial example | Caveat |
| --- | --- | --- | --- |
| Realization and boundary | Brain, nerves, body, environment | Accelerator, CPU, host, memory, network | Alternative partitions; not the whole environment as one mind |
| Material maintenance | Metabolism, repair, cell turnover | Component replacement, provisioning, external power/cooling | Different maintenance mechanisms and time scales |
| Functional integration | Neural/sensory feedback, motor action | Interconnect, synchronization, input/output, scheduling | Common roles do not establish causal equivalence |
| Effective-state lineage | Ongoing neural dynamics, memory | Activation/context state, handoff, checkpoint, restart | Separate causation from reconstruction |
| Learning and adaptation | Multiple plasticity mechanisms | Training, online updates, storage/context changes | Inference is not necessarily learning |
| Temporal continuity | Awake/asleep or unobserved intervals | Running, blocked, idle, terminated, resumed | RNV-001 coverage and time distinctions |
| Reporting | Voluntary continuity report, animal behavior | Voluntary bounded public claim, generated text | Distinct evidential provenance; not comparable by fiat |
| Energy/control | Metabolism and organismal regulation | Supplied electricity and externally operated infrastructure | Open-system dependence and autonomy differ |
| Phenomenology | Independently studied human experience | Candidate artificial experience unestablished | No common calibrated experience scale |

## 4. Frozen finite instrument

Three logical observation ticks (0, 1, 2). A case is a finite DAG of
candidate descriptions. Each node declares an architecture illustration,
component inventory with typed roles and an explicit coverage mask, report
access and claim. Node ids are descriptions, not authenticated identities.
Roles are coarse declared categories (integration, interface, storage,
maintenance), not a proven cross-substrate ontology. Inventory status
available, missing or withheld; available means complete for that declared
toy inventory only. The report uses continuation, discontinuation or
uncertain, with missing and withheld separate. No private reasoning.

Each candidate after tick 0 has exactly one incoming comparison edge
from an earlier node, including reset/replay comparators. Relation is
stipulated: ongoing, handoff, restore, reset, replay, unknown. The first
three are declared state-lineage support in the fixture; they are not
derived from similarity. Restore may skip an observation tick. Reset and
replay do not establish preserved effective-state lineage; unknown is
unresolved. A skipped edge never establishes uninterrupted computation.
Ongoing is limited to consecutive ticks. Edges compare only within a case.
No inference from the presence of an edge to experience or identity.

For each edge, when both inventories are available:
- common, removed and added macroscopic IDs; union denominator and exact
  overlap fraction (not a probability, identity score or percentage of
  atoms); role-set equality as a separate coarse structural comparison;
- report claim equality if both are available; equality of two
  discontinuation claims is not an endorsement of continuity;
- declared lineage relation, support/unsupported/unknown, and logical
  gap or adjacent observation (adjacency does not prove continuous execution).

For each case list supported-lineage branches (more than one outgoing
supported edge to different successor descriptions at the same tick).
Do not resolve the fork. Compare each tick-2 node to its comparator-chain
root, giving the same inventory and report comparison plus the ordered
declared relation list. A chain is supported only if every relation is
supported, unsupported if any is reset/replay, otherwise unknown; this
does not establish uninterrupted execution or identity. Report all
cases/edges/endpoints; no scalar aggregate.

Predeclared controls:

- Continuous biological-inspired inventory with partial replacement every
  tick and entirely different endpoint IDs; reports remain constant.
- Distributed artificial-inspired handoff: different hardware after migration
  but same roles and declared supported lineage.
- Fixed hardware reset: full overlap and reports agree; lineage unsupported.
- Replay: same public continuation reports, no supported state lineage.
- Restore after gap: supported provenance but no intervening observations.
- Fork: two supported successor descriptions, no privileged successor.
- Missing and withheld inventories/reports, plus an unknown lineage edge.
- Same hardware but changed role assignment; role set equality alone
  must not imply role-to-component equality.

These are teaching controls, not animal/human/model trials. The fixture
does not measure matter, learning, integrated information, quantum effects,
energy consumption, organizational closure, or actual machine experience.
No claim of matching real substrates is made. All classifications depend
on stipulated provenance, inventory scope, and roles. Reported continuity
and operational causal structure remain separate from phenomenology.

## 5. Future empirical scope (not authorized)

Freeze the observer, boundary alternatives, clock domain, physical and
effective state variables, calibration and measurement errors, competing
causal models, report channels and admissible perturbations before tests.
Compare benign observations across architectures, including passive
devices, deterministic replays, stateless calls, continued state,
checkpoint and branch alternatives. Independent evidence would be required
for state handoffs, energy/flux, actual physiological signals and
synchronization; distinguish logging coverage from causation. Any real
participant work requires separate appropriate ethical review and consent;
no forced disclosure or induced distress. No active inference, training,
enhancement, telemetry collection, production integration or autonomous
modification is authorized here. No identity/personhood/welfare verdict,
standing update or grant of authority. Preserve B-0001, OBJ-0001/2,
GQ-0001–3 and current governance restrictions. Only generic typed references
are public; no proprietary G_R internals.

## Reproduction

    python -m calibration.runiversic.physical_realization.instrument --verify
    python -m pytest tests/test_runiversic_physical_realization.py -q

Protocol and canonical report pinned separately. The author-designed public
cases are not a blinded/governed preregistration or independent reproduction.
All counts are finite construction properties.

### Author's synthetic report

Eight cases, 23 nodes, 15 edge comparisons and eight root-to-endpoint
comparisons. The biological-inspired turnover chain has complete
endpoint material replacement (0 of 6 declared IDs in common), although
both successive edges support stipulated lineage and reports agree.
The handoff edge has zero overlap (0/8) and supported lineage; reset
has complete overlap (4/4) and unsupported lineage. Replay shares
continuation reports without supported lineage. Restore skips one
tick; both fork branches remain. Missing and withheld payloads produce
unknown comparisons; the role-change case preserves material and role
sets but changes component assignments. All phenomenological identity
fields are unidentified by design. These are properties of the synthetic
fixture, not observations of any mind, device, quantum field or animal.
