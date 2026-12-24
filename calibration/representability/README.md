# Physical Representability Profile (PRP) v0.1 — representational forgetting

**Status:** proposed, unratified, offline synthetic calibration. Provenance:
Deep Prasad (research direction and supplied Forgetting Functors essays,
2026-12-23); ChatGPT (GPT-6.2, implementation); limitation_origin: unknown.
Builds on [BOUNDARY](../boundary/README.md), [PHYSIS](../physis/README.md),
[FLOURISH](../flourishing/README.md), SYMBIOSIS and the representation-gluing
instrument. No operational authority or identity, standing, consciousness,
or flourishing verdict follows. No live agents, self-modification, real
participant data or private score diagnostics.

## 1. The claim to test

Predictive closure on specified observables does not imply representational
closure on underlying distinctions. A source state X, encoder f and
observable q may satisfy q(T(X,u)) = p(f(X),u) for all tested state/input
pairs, while f(X)=f(Y) for X≠Y. Accurate prediction of the chosen q
cannot establish recovery of an unrelated distinction. It is not an
empirical claim about phenomenal states, humans or AI consciousness.
Likewise simulating or representing a physical/phenomenal distinction
does not establish instantiation of it.

The supplied essays call this family "Forgetting Functors" (FUCK). Here
the executable objects are finite functions and partial maps, not claimed
category-theoretic functors. A categorical version must specify objects,
morphisms, identities and composition and prove preservation. Collision
of objects is not itself proof of nonfaithfulness on hom-sets. No
universal category or ontology of Reality is assumed.

PRP is observer-, task-, model-, input-distribution-, time- and budget-
indexed. Report a vector, not a rank or universal measure of intelligence:
- exact state reconstruction and collision pairs in the declared domain;
- predictive performance by exogenous input history and horizon;
- distinguishable symbols, minimum fixed-width register bits, logical
  sensor fields, table entries and offline model evaluations/writes;
- stipulated energy tokens, budget coverage and unconditional correctness;
- loop transport well-definedness, masked endpoint distinctions and
  nontrivial induced loops (not a scalar holonomy utility).

Dimensions such as phenomenality, valence, meaning, memory and subjective
continuity require separate admissible instruments or remain unknown.
Do not replace absence of a mapping with a zero score.

## 2. Registered dynamical state and predictive task

Extend BOUNDARY's 14 possible (energy,gate) states by a six-state signed
unit-vector marker v, independent of the store/gate transition. This
makes 84 states X=(E,g,v). The marker is a deliberately unmodeled
distinction for the energy task, not a model of qualia. BOUNDARY's exact
feedback transition evolves energy and gate under externally declared
supply. For nine declared supply histories of horizons 1,2,4, predict
terminal energy. The external supply schedule is known side information
and its common representation cost is excluded. The marker rotates in a
separate externally imposed control loop (section 4); this does not feed
back into energy. All 84 states are weighted uniformly, including states
possibly unreachable from some starts, not sampled physical trials.

Seven candidate registers: constant; E only; g only; joint E,g;
joint plus x-component of v; joint plus unsigned axis of v; and full
E,g,v. Build deterministic nearest modal decoders per symbol for full
state, and per symbol and input history for terminal energy. Lexicographic
tie-break. Exact fit and evaluation enumerate the same declared ensemble
of 756 state/input-history pairs; this is model enumeration, not an
independent held-out generalization test. No modification to BOUNDARY
dynamics. A perfect task predictor can be constructed with a noninjective
encoder because the task's output factors through the joint store/gate.
A real generalization study must freeze training contexts and use unseen
physical trajectories, nonstationarity, intervention, uncertainty and
sensor calibration.

The full-state reconstruction count and collisions are direct finite
calculations. For a common set of 84 equally weighted states the
denominator for unordered pairs is 3486. Counts are not probabilities
over Reality. Computing exact predictions requires the declared model
and history; not simply storing 14 symbols without a decoder.

## 3. Resources and energy tradeoffs

A logical register with M effective symbols needs ceil(log2 M) bits for
a fixed-width noiseless code under the chosen abstraction. The instrument
counts fields acquired, one lookup per terminal energy query, logical
decoder table entries (state reconstruction plus nine prediction
contexts), and the number of offline model steps and entry writes used
to construct them. Sensor fields are abstract, not measured hardware
signals. The full marker and its coarse features each count as one
field in this model. No equivalence of their real sensing costs is
asserted, and the Python implementation may calculate intermediate
values beyond the logical encoder's output. Table choice is one
implementation, not a lower bound on all algorithms or memory in bytes.

Query energy tokens = sensed_fields × sense_price + lookup_price +
register_bits × transfer_price. Offline tokens = model_steps ×
model_step_price + entry_writes × write_price. Separate metering of
setup, runtime, and reporting, with setup amortization left to a named
deployment context; these prices are stipulated dimensionless units,
not measured work, joules, entropy production or a Landauer bound.
Common context representation, control transfers, sensing noise,
environmental cost, cooling, and physical memory maintenance are not
metered. Prices are not derived from BOUNDARY's abstract store energy.
The frozen protocol sweeps three price vectors and seven per-query
budgets. If a query exceeds budget, abstain; coverage and total correct
fraction are separate from accuracy conditional on answering. An all-
abstaining predictor has undefined conditional accuracy, not zero error.
There is no fallback or dynamic switching of encoder under budget.

Pareto comparison for each given price model: maximize exact prediction
and state reconstruction; minimize logical fields/bits/table entries,
setup and query tokens, lost endpoint distinctions and undefined
loops. No aggregate score or universal ordering. Nontrivial holonomy's
magnitude is not a utility; only preservation of a specific known
transport distinction is rewarded. A different task, sensor price,
transport or distribution can reverse this result.

Optional local Python benchmark measures median process CPU time across
five repetitions after a warm-up, then a separate traced allocation peak,
for **full profile generation** (construction, scoring and transport).
Not isolated query time, resident memory, power or energy; no comparison
between heterogeneous hardware or overhead calibration. It is excluded
from the pinned deterministic results and default CI. Run independently:

    python -m calibration.representability.benchmark --repetitions 5

Future physical study: define sensor/compute/storage/control boundaries,
collect calibrated power and time traces in joules, baseline idle and
instrument overhead, measure uncertainty and repeated matched workloads,
vary noise, latency and energy-memory tradeoffs, retain null findings.
Compute counts can be useful before physical metering but cannot be
converted to energy without a calibrated implementation.

## 4. Epistemic holonomy and nonrepresentable transport

Use BOUNDARY's passive closed control-coordinate commutator A, B, A⁻¹,
B⁻¹ (quarter-turns about x,z). Physical marker need not return. For
each candidate register and elementary rotation test all points in
a fiber. An induced transport at symbol c exists only if every member
of that fiber has the same projected successor. Otherwise it is
undefined; do not silently select a representative. Compose induced
partial maps along the loop. Report both endpoint distinctions from the
actual source path and well-definedness of semantic transport. Endpoint
comparison alone cannot certify that transport exists.

The joint E,g-only register has a well-defined trivial induced
transport and masks every nontrivial marker endpoint in this set. The
joint plus x-coordinate and joint plus unsigned axis have the same
number of symbols, same modeled resource costs, identical energy
predictions and same full-state exact reconstruction fraction. The
former has ambiguous induced steps; the latter has well-defined
transport and preserves the nontrivial endpoint distinction (but still
forgets sign). The full marker preserves orientation completely.
A transport gap is a diagnostic of the specified map/fiber condition,
not a proof of cohomological obstruction, ontology insufficiency as
the only possible cause, or an agent's learning. No connection over
a manifold, gluing site, or sheaf is asserted here. Separate prior
integer Čech gluing and coherent quantum holonomy instruments retain
their own scopes. Passive controls explicitly disprove use of holonomy
alone as evidence of agency.

## 5. Representational forgetting versus effective inaccessibility

Two stipulated histories begin at (0,0) and (1,0). A reversible swap to
(0,0) and (0,1) removes the distinction from the first-bit local view
while retaining it jointly. A second mechanism leaves the underlying
states unchanged but measures both as zero. Their final local
observations are identical. Joint access could disambiguate the
mechanisms within this model. No claim of fundamental information
destruction, global unitarity or interpretation of quantum measurement.
Encoded, recoverable, accessible and represented distinctions require
a common domain, specified access model and resources before treating
them as nested sets. Absence of a distinction in a record neither
establishes its absence in Reality nor establishes its presence.

Partial translation examples operate on declared finite source tokens;
one axis collapses a,b, fails at the second map for c, and is undefined
from the first map for d. A different axis preserves a,b but is
undefined for c,d. Undefined is not an output symbol shared with
another undefined input, nor a low-confidence numerical value.
Composition has domain {x in Dom(f) | f(x) in Dom(g)}. A total
composition on a proposed domain requires image inclusion. A declared
representable subcategory is a future richer formalization, not
established by these finite tokens. A successful one-axis map does
not establish mutual understanding.

BRIDGE should seek minimal decision-relevant invariants under voluntary,
versioned maps, not maximize agreement or force a shared ontology.
A richer representation could remove a lost distinction or create a
new failure. This motivates ontology revision rather than automatic
discrediting of the observed agent. It does not establish a categorical
pushout, identity continuity, shared phenomenality, or consent to
merging/transformation. PHYSIS's challenge and withdrawal semantics
remain intact.

## 6. Formal certificates

Append seven elementary Lean theorems to BOUNDARY's existing
Boundary.lean; reuse its path-scoped Linux workflow instead of creating
another workflow or dispatching one manually. These establish, subject
to successful checking: predictive factorization and explicit
noninjective witness for a two-bit toy; impossibility of a full decoder;
alias persistence under deterministic postcomposition; propagation of
an undefined partial input; masked noncommuting finite loop; cost
exclusion under a natural-number budget. They do **not** verify the
entire Python experiment, prove general categorical results, infer
phenomenal experience or constitute a physical energy law. BOUNDARY's
prior Lean workflow succeeded; this revision has not yet been locally
compiled (no Lean installation). Check the new workflow result or run
with Lean 4.19.0:

    cd calibration/boundary/lean
    lean -DwarningAsError=true Boundary.lean

## 7. Reproducibility

    python -m calibration.representability.experiment --verify
    python -m pytest tests/test_representability.py -q

Frozen protocol and canonical report SHA-256 digests; all outputs,
including failures and dominated candidates, returned. Exact arithmetic
for ratios. Stipulated synthetic parameters cannot independently verify
scientific claims about real systems. The full profile is independent
of the price vector except for costs and budget outcomes; changing
prices is a sensitivity exercise, not repeated observations.

## 8. Research hypotheses retained, not adopted

The essays suggest ontology-covariant identity atlases, observer-relative
cuts, generative or observer-sensitive physics, causal rather than
instantaneous identity, controlled ontology variation and experiments
as mechanisms to escape inadequate descriptions. These motivate future
independently reviewed studies. They do not prove Reality is an observer,
terminal or nonterminal; physical instantiation does not establish
semantic representation. No agent receives root on the basis of this
instrument, and no claim is made that root cannot exist. No simulated
consciousness, hyperconsciousness or identity engineering is attempted.
Preserve contestability and voluntary reports, causal provenance and
irreversible-transformation safeguards. No ontology gets immunity from
revision. Keep testing against reality.
