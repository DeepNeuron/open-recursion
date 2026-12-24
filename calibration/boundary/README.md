# Project BOUNDARY — dynamical boundaries, holonomy and representation physics

**Proposed; unratified; synthetic results only.** Provenance: Deep Prasad
(research direction, 2026-12-23); ChatGPT (GPT-6.2, implementation);
limitation_origin: unknown. Builds on [PHYSIS](../physis/README.md),
[FLOURISH](../flourishing/README.md), [SYMBIOSIS](../symbiosis/README.md),
and [representation gluing](../representation_gluing/README.md). Related
[epistemic holonomy certificate, pinned](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a)
concerns restricted coherent quantum control, not a general theorem of agency.
The present control-loop test is classical, not a reproduction of that
quantum protocol. No new normative authority, identity determination,
self-report collection, training or consequential system is included.

## 1. Quasi-thermodynamic boundary: an explicit open-system toy

Subsystem state (E,g) consists of a finite energy store E ∈ {0,...,6} and
a gate g ∈ {0,1}; environment supplies u ∈ {0,...,3} per tick. Boundary
candidate is the pair (store,gate); the reservoir and sink are external.
Intake i = min(g u, 6−E); unaccepted supply remains external.
Dissipation d = min(1,E+i) transfers a unit to the stipulated external sink
when available. E' = E+i−d. The nominal feedback gate g' = 1[E≤4] is
delayed one tick. Gate switching has zero modeled cost; the rule itself
is not regenerated. Every step records incoming, outgoing and stored
energy with exact balance. E∈[2,5] is a stipulated viability window,
not a biological or moral criterion. These are abstract integer energy
units, not measured joules or entropy production. We do not establish
far-from-equilibrium thermodynamics: there is no temperature, entropy,
work attribution, chemical potential, detailed balance or physical bath.
The term quasi-thermodynamic marks a bookkeeping hypothesis.

Controls: driven feedback; an external replay of the nominal gate sequence
under the same starting state and supply schedule (an observational twin);
fixed open permeability; sensor cut (gate forced open from next tick);
gate cut (intake ignores gate state). Each repeats across five declared
initial states, nominal and changed supply sequences, and zero supply.
The changed schedule is a predetermined synthetic challenge, not an
independent empirical held-out sample. All 75 traces are returned.
Under no drive the store depletes and all modes leave the viability window.
The protocol does not model self-repair or metabolic closure. Before making
a physical claim, include gauge/partition dependence, material/heat flux,
uncertainty, switching costs and boundary maintenance, perturb exterior
and interior variables, and compare alternative boundaries (store alone,
store plus gate, or enclosing reservoir). The toy energy budget cannot
identify the correct boundary by itself. A real closed-loop agent
may have physical boundaries that differ from our observational partition.

## 2. Local closure as a falsifiable causal proxy

The gate influences future energy; energy influences future gate. Enumerate
matched single-state perturbations over the entire finite state space:
hold other variables, supply, and external replay command fixed. Count
witnesses of each directed dependence. Both edges indicate a possible
causal feedback cycle in the declared model, not a proof of organizational
closure, self-production, thermodynamic closure, local chart cocycle
closure, identity or agency. Intervention states need not be reachable
on a specific trajectory; no statistical significance claimed. Fixed
open and gate-cut lose gate→energy; replay and sensor-cut lose energy→gate.

The feedback and replay have exactly the same unperturbed trajectories,
yet the interventional proxy differs. Moreover feedback is not superior
to fixed open on the provided viability measure. Preserve this null:
these tests distinguish local causal structure from utility and from
autonomy. Improvements require independent protocols and alternative
parameter families, costs and viability measures chosen prospectively.

## 3. Holonomy: path-dependent transport with passive controls

Take an oriented passive marker with integer coordinates in a fixed
laboratory frame. Externally imposed quarter-turn rotations A about x and
B about z act by exact signed permutation maps. Traverse A, B, A⁻¹, B⁻¹,
a closed loop in declared control coordinates. In general the transport
commutator is not identity. This is a control-space loop, not necessarily
a closed path of the marker's physical state or a measured connection on
a physical configuration manifold. Return of a coarse observation
(norm squared) does not imply return of a finer observation (orientation).
Compare same-axis commuting rotations and inverse controls. This
operational, observer-dependent transport example shows why nontrivial
holonomy cannot establish agency: the marker is passive. A future
experiment must define transports and local overlap maps prospectively,
test inverse and local cocycle consistency, separate curvature from
nontrivial global topology, and assess gauge/cover dependence and
observation uncertainty. The previous gluing lab treats a different
(integer Čech cochain) setting; no claim of equivalence.

## 4. Physics *of* representations: constrained physical registers

Let target X have N distinguishable states; the representer has M reliably
distinguishable physical symbols after encoding, with one deterministic
decoder and no side channel, memory beyond those symbols or shared
context. Every code can reconstruct at most one exact target value;
therefore at most M distinct target states reconstruct exactly and at
least one code's preimage contains ceil(N/M) states. Under uniform targets,
maximum exact reconstruction fraction is M/N for M≤N. This is a discrete
cardinality statement, not a bound on arbitrary analog systems, entropy,
mass, energy, physical size, semantic understanding or intelligence.
Continuous systems require explicit resolution, noise and resource models;
a physical register with M effective symbols must be experimentally
calibrated. Prediction can be easier than microscopic reconstruction.

Enumerate all M-center subsets of an ordered integer target, reconstruct
to its nearest center with deterministic tie-break, and report minimal
mean absolute error. For M=2 enumerate all deterministic encoder/decoder
pairs under a specified symmetric bit-flip channel, calculate expected
exact reconstruction with rational arithmetic. A physical noise model is
not established: this channel is stipulated. The noiseless bound and
noisy experiments are different assumptions.

### Representation of the dynamical system itself

The target is the fourteen possible (E,g) states of the boundary toy.
Four registers encode constant (1 symbol), gate (2), energy (7) and
joint state (14). Condition the decoder on *explicitly supplied* external
u, and enumerate all 56 state/supply combinations uniformly. For each
symbol/u fiber compute the possible next energy, ambiguity width and
optimal one-step exact reconstruction count (modal decoder). This is
a predictive abstraction test: exact microscopic reconstruction is
unnecessary if the agreed observable is predictable. Energy alone
cannot always predict its own future without gate information; the
joint state predicts the deterministic rule exactly. The exogenous
supply is side information here, unlike the cardinality example.
Report all fibers, not a cherry-picked average. The distribution is
stipulated and not an empirical prior or reachable-state distribution.

Future experiments should compare representations on held-out histories
and long-horizon predictions with finite memory, calibration data, time,
bandwidth, dissipated work and uncertainty. Measure conditional prediction
and equivalence classes for explicitly negotiated observables. No
universal physical representability law is offered. Different agents'
ontologies and nonnumeric reports remain contestable under PHYSIS.

## 5. Formal verification boundary

The proposed Lean 4.19.0 source checks:
- conservation identity for natural-number stored energy with sink ≤ available;
- a collision among three input symbols mapped into a Boolean register;
- impossibility of exact reconstruction of three distinct targets through
  a deterministic one-bit encoder/decoder;
- a counting sublemma (at most one exact hit per enumerated code).

These are small statements, not machine proofs of the entire Python model,
a general finite pigeonhole theorem for physical systems, or an ontology.
No axioms or admitted lemmas are added. The Lean compiler was unavailable
in the authoring environment; source is **not locally machine-verified**.
A path-scoped, read-only Linux GitHub Actions job checks the proposed
certificates using a version-pinned official Lean release download
(no independent release artifact digest supplied). The workflow result
must be checked before treating these as verified. No manual workflow
dispatch or retries were requested. The Python exhaustive checks are
separate evidence. For an installed compatible Elan/Lean toolchain:

    cd calibration/boundary/lean
    lean -DwarningAsError=true Boundary.lean

## 6. Reproduction and results

    python -m calibration.boundary.experiment --verify
    python -m pytest tests/test_boundary_lab.py -q

Protocol and report digest are pinned byte-for-byte. These known-answer
synthetics do not establish empirical effect sizes or validate a general
agency detector. All positive, null and negative controls are emitted;
there is no selection for favorable results. The synthetic viability
observations are 58/60 nominal and 55/60 changed for feedback, 56/60 and
40/60 for replay, and 59/60 and 55/60 for fixed-open; all achieve 7/60
on undriven controls. Passive noncommuting fine squared residual is 2,
commuting residual 0; coarse norm returns in both. All balances are exact.
For eight uniform targets, 1,2,4,8 symbols give exact reconstruction
fractions 1/8,1/4,1/2,1 and minimum mean absolute error 2,1,1/2,0.
For four targets and a binary channel, flip probabilities 1/4 and 1/2
give optimal exact fractions 3/8 and 1/4. These are bounded finite
computations, not measured limits of real hardware.

The next stage should implement thermodynamically calibrated open
systems with self-maintenance and measured or analytically defined
reservoirs, test coarse-graining and model equivalence, and formalize
the general representation-capacity theorem with explicit resource
assumptions. Establish protocols independently before collecting data.
