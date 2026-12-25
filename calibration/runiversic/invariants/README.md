# RNV-004 — Observer Invariants, Substrate Transport and Epistemic Holonomy

**Status:** proposed, unratified; v0.1 offline synthetic known-answer
controls. **Provenance:** Deep Prasad (research direction, 2026-12-25);
ChatGPT (GPT-6.2, formalization and implementation, 2026-12-25);
limitation_origin: unknown. Original Apache-2.0 contribution.
Companion to [RNV-001](../README.md), [RNV-002](../physical_realization/README.md),
[RNV-003](../zeno/README.md), [FLOURISH](../../flourishing/README.md),
[BOUNDARY](../../boundary/README.md), [Physical Representability Profile](../../representability/README.md),
and [representation gluing](../../representation_gluing/README.md).
No previous protocol, objective, standing, or governance record changes.

## 1. Research conjecture

Which structures in a candidate observer description survive changes
of physical realization? Which are lost, which depend on path ordering,
and which cannot be identified? A physical transformation might leave
some observations invariant while changing underlying state,
realization, memory access, or causal organization. Invariance of a
description is not independence from physics, numerical identity, or
phenomenological continuity.

Do not assume that a human, dog, local model, or distributed agent has
the same state alphabet, causal dynamics or experience. A comparison
between them would first need independently justified state descriptions,
boundary choices, admissible physical interventions, and a mapping of
observable quantities. In this first instrument "substrate" is a label
for a fictional realization of a finite description, not a measured device.

## 2. Connection to epistemic holonomy

The [epistemic holonomy certificate at pinned revision
b39b6fa](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a)
studies restricted coherent control discrimination. For its specific
quarter-turn hypotheses and epsilon = pi/3, it reports a nine-traversal
interleaved word with D^2 = 243/256, versus an unlimited grouped ceiling
D^2 = 3/4. This is a scoped order-sensitive discrimination result; not
a claim of consciousness, a theorem about observer identity, or a
general quantum advantage. The certificate has not been rerun here.

RNV-004 asks a different, classical finite question: if two descriptions
are related by a candidate transport between their state alphabets, how
much of their path-order structure is preserved? The toy loop
commutator below is motivated by order-sensitive controls, and does not
implement the quantum protocol or reproduce its discrimination bound.

The earlier representation-gluing instrument tests integer translations
and a declared nerve's cocycle/exactness. Here we use finite permutations
on a graph with no asserted filled 2-faces. Nontrivial loop products are
graph connection holonomies relative to supplied maps. No cohomology
class, manifold curvature, or autonomous agency is inferred.

## 3. Formal transport test

Let G be a declared directed graph with reverse edges, X_v and Y_v
finite state alphabets at each vertex. Each oriented edge e:u->v carries
bijections P_e:X_u->X_v and Q_e:Y_u->Y_v, with the reverse map the inverse.
Let f_v:X_v->Y_v be a declared candidate cross-realization map, possibly
many-to-one; missing maps are distinct from failed maps.

For each observed edge and every source state x, test the commuting square:

    f_v(P_e(x)) = Q_e(f_u(x)).

Return the individual mismatches; no scalar identity score. When all
squares commute along a path w, composition yields

    f_end(P_w(x)) = Q_w(f_start(x)).

For a loop at base v, when f_v is bijective, it follows that

    Q_w = f_v P_w f_v^(-1).

Thus holonomies are conjugate: cycle-length multiset, fixed-point count,
permutation order and identity/nonidentity are invariants of the declared
finite transport under bijective relabeling. The generated group's orbit-size multiset is also invariant under a common
base conjugacy for U and V. A real-valued feature invariant under both loops
is constant on each orbit; the orbit partition therefore describes exactly
which distinctions such features may retain within this finite model.
The actual moved labels,
coordinates and representations need not match. Cycle types alone do not
prove the supplied transport squares commute. Closed-loop tests alone do
not imply intermediate edge compatibility (a defect can cancel).

For noninjective f, a commuting square is a semiconjugacy, not generally
an equivalence. If f is surjective, the target is a quotient description;
a nontrivial loop on X may become trivial on Y. A source distinction survives
relative to f only if the images distinguish it. A non-surjective map
does not constrain behavior outside its image. Missing edges/maps prevent
a positive complete certificate: distinguish unknown from failed.
No extrapolation beyond the supplied finite graph or accessible paths.

We distinguish coordinate relabeling within one description (gauge
transformation of graph connection: P'_e=g_v P_e g_u^-1) from a proposed
physical-realization relation. The identical algebra provides a
known-answer control, not evidence that a real hardware change implements
the candidate map.

## 4. Frozen finite protocol

Five chart vertices o,a,b,c,d; two independent oriented cycles
U=(o,a,b,o) and V=(o,c,d,o). Reverse edges use exact inverse permutations.
No filled triangles; the loops are not contracts in a physical space.
Word order is chronological: UV means U then V, and K=UVU^-1V^-1.
Base source alphabet has four states, target has two or four depending
on the case. U is the transposition (0 1), V exchanges (0 2) and (1 3);
all other forward edges use identity. Compare U, V, UV, VU, K at o.
Report U/V order contrast per starting state and the image distinction
under the supplied f_o. Equal endpoints do not establish equality of
histories. Cycle type, fixed points, order and identity flag are exact
permutation properties. Also enumerate joint U/V orbits and their images
under the declared base map; unknown generators make the orbit report
unknown. No quantum states or physical energy are modeled.

Predeclared control families:

- Identity: all maps and descriptions unchanged.
- Gauge relabel: vertex-specific bijections, every edge square commutes;
  loop permutations can differ literally but stay conjugate.
- Surjective quotient: f=(0,0,1,1) at every vertex. U collapses to
  identity, V to a swap; the nontrivial commutator collapses to identity,
  despite exact compatibility. UV/VU distinctions lost under projection.
- Non-surjective map: the same two-element quotient is embedded in a
  four-state target with independent behavior off its image. Edge
  compatibility does not constrain the inaccessible orbit.
- Changed loop: target U identity but V unchanged; fails supplied
  bijective transport.
- Cancelled edge defect: target maps on two successive U edges changed
  by the same involution. All tested loop products unchanged, even
  though the proposed identity maps fail at intermediate edges.
- Missing transport: an edge unavailable, all affected path results
  unknown, not identity.
- Missing correspondence: one vertex map unavailable; affected edge
  squares unknown even if loop products can be computed and compared.
- Incompatible quotient: choose a target edge inconsistent with the
  supplied quotient map; explicitly fail rather than treating all
  coarse descriptions as valid.

Map cardinality is reported separately from evidence coverage.
Only if all forward squares pass is the declared finite connection
compatible; reverse squares follow from invertible edge maps, even for
a noninjective f. A failed square remains failed when others are unknown;
if no failure and any square unknown the certificate is unknown.
Every finite case, state mismatch and tested path is returned, including
negative and inconclusive controls. No empirical sample, fitted model,
blinded evaluation or governed preregistration.

## 5. Candidate observer invariants: where we go next

The mathematical guarantees concern declared maps, not the identity
of a physical observer. Candidate physical axes for later studies:

| Candidate | Required test or caveat |
| --- | --- |
| Observable task dynamics | Matched probes and transition closure, not answer agreement alone |
| Order-sensitive distinctions | Path-resolved interventional contrasts and known passive controls |
| Memory accessibility | Information recoverability with declared access masks (RNV-001) |
| Boundary and causal lineage | Independently evidenced realization/handoff (RNV-002) |
| Relational coordinate invariance | Boundary/frame coverage and observational ambiguity (RNV-003) |
| Affective evidence | Separate construct and voluntary report channels (AEM); no automatic transport of welfare |
| Subjective or numerical identity | No identified bridge; remain unresolved |

A physical application needs independently reviewed mappings, topology,
probe families, unit/frame conventions, coverage, time horizon, measurement
error, equivalence criteria, nuisance variations, and held-out negative
controls. A failure may be bad representation rather than loss of an
underlying property. An exact abstract map may hide physical differences.
No real participant/data, live model inference, training, telemetry,
capability enhancement, quantum experiment, forced disclosure, induced
distress, autonomous modification or consequential work authorized here.
No rights, standing, experience or identity verdict. B-0001, OBJ-0001/2,
GQ-0001–3 and the authority record remain unchanged. Generic public graph
and finite map vocabulary only; no proprietary G_R internals.

## Reproduction

    python -m calibration.runiversic.invariants.instrument --verify
    python -m pytest tests/test_runiversic_invariants.py -q

Protocol and canonical report bytes pinned separately; digests do not
authenticate provenance. Author-designed teaching controls are not
independent reproduction.

### Author's synthetic report

Nine cases, 54 forward edge squares, 45 loop profiles and 36 order-contrast
state entries. Four complete connection certificates pass; three fail;
two are unknown. In the relabeling control the commutator permutation
changes from [1,0,3,2] to [2,3,0,1] but both have cycle lengths [2,2],
zero fixed points and order two. The surjective quotient passes every
square yet maps the commutator to identity and erases all four starting-state
UV/VU endpoint distinctions. Non-surjective embedding leaves a target
orbit outside the image. The cancelled edge defect passes every tested
loop square while failing two intermediate squares. Unknown edges or
maps do not count as passing. These are exact design-specific teaching
controls, not evidence that observer invariants or experience persist
in real hardware.
