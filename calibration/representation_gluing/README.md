---
class: descriptive
status: proposed
provenance:
  author: chatgpt
  requested_by: deep-prasad
  model_version: gpt-6.2
  date: "2026-12-17"
  limitation_origin: unknown
  notes: Synthetic mathematical instrument, designed at the founder's request.
---

# Representation gluing: an exact degree-one instrument

Discussion proposal, complementing [ADR-0010](../../decisions/ADR-0010.yaml)
and [ADR-0011](../../decisions/ADR-0011.yaml). No experiment on models has
been run. No change to a research objective, existing pre-registration,
verification credit, standing, provider classification, or operational
permission is proposed. This is local, human-operated, standard-library
arithmetic on invented examples and unit tests. It never calls a model.

## What is measured

Let the vertices of a finite simplicial nerve be local representation
charts. Edges indicate declared nonempty pairwise overlaps and triangles
indicate declared nonempty triple overlaps. A triangle is not inferred
merely because three pairwise edges exist. For this first instrument,
assume our charts are torsors for the additive group of integers: each
pairwise coordinate transition is an **exact integer translation**, supplied
from a specified observation protocol. It is not learned from model labels.
Write $t_{uv}$ for the translation from chart $u$ to chart $v$;
$t_{vu}=-t_{uv}$. This is a 1-cochain on the specified nerve.

* Pairwise feasibility: separately, each edge constraint can be satisfied.
* Local consistency: on every declared face $(u,v,w)$, require
  $t_{uv}+t_{vw}-t_{uw}=0$. This is the 1-cocycle condition $\delta t=0$.
* Global gluing: find origins $x_v$ with $t_{uv}=x_v-x_u$ on **every** edge.
  This is exactness, $t=\delta x$. A closed but non-exact cochain is a
  nonzero class in $H^1(K;\mathbb{Z})$, the simplicial/Čech cohomology of
  the given nerve with these constant coefficients.

The word gluing here means trivializing transition translations, not
violating the sheaf gluing axiom. If actual sections of a sheaf agree under
all its restriction maps, they glue by definition. In this example each
edge may admit an alignment in isolation without there being a single
compatible choice of origins for all charts. A nonzero loop residual
obstructs that global trivialization. We make no claim about cohomology
of an underlying space unless its nerve and coefficient assumptions are
justified (for example, by an appropriate good cover).

## Implementation and certificate

`analyze_gluing(vertices, overlaps, faces=())` selects a deterministic
spanning forest, sets one root origin to zero in each connected component,
and propagates the translations along tree edges. For each non-tree edge
$u\to v$, it reports the explicit closed walk that traverses that edge,
then returns along the tree, with signed sum

$$r_{uv}=t_{uv}-(x_v-x_u).$$

All forest edges satisfy the equations by construction. Therefore a global
solution exists exactly when every residual vanishes; any global solution
would telescope to zero around each closed walk. Closure on every declared
triangle is tested first. If closure fails, the input is not a cocycle, so
calling the result a nonzero cohomology class would be incorrect.

| Status | Meaning |
| --- | --- |
| `glues` | Every edge constraint admits a simultaneous solution. A witness is returned. |
| `not-a-cocycle` | At least one declared face fails closure. Not a cohomology class. |
| `obstructed` | All declared faces close but some closed walk has a nonzero sum. |

All face residuals and fundamental-cycle residuals (including zero) are
returned. They quantify inconsistency in the supplied integer units, not
an architecture-independent scale of "how much" a system fails to glue.
Cycle lists depend on the supplied nerve and chosen forest. Adding a
coboundary $t'_{uv}=t_{uv}+g_v-g_u$ leaves every closed-walk sum unchanged.
Changing the cover, coordinate units, or observation protocol need not
preserve these fingerprints. No aggregate independence score is offered.

A graph with no cycles has no cycle test; a graph with no declared faces
has no triangle test. A disconnected graph has separate origins. Absence of
an obstruction on a sparse or disconnected input does not certify coverage.
Do not treat unknown overlaps as zero or silently add a face. Retain the
cover and the reasons for its omissions separately in any future study.

## Worked example (fabricated, not a model result)

```python
from calibration.representation_gluing.gluing import analyze_gluing

vertices = ("a", "b", "c")
offsets = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 4}
ring = analyze_gluing(vertices, offsets)
assert ring.status == "obstructed"
assert ring.cycles[0].residual == 1
assert ring.global_origins is None

# Same pairwise data, but a real triple overlap would contradict closure.
filled = analyze_gluing(vertices, offsets, [("a", "b", "c")])
assert filled.status == "not-a-cocycle"

# Repairing the invented translation gives an exact cochain.
consistent = analyze_gluing(vertices, {**offsets, ("a", "c"): 5})
assert consistent.status == "glues"
assert dict(consistent.global_origins) == {"a": 0, "b": 2, "c": 5}
```

The tests also include a six-triangle annulus with every edge in a face:
all six triangle sums vanish, yet a loop around its hole has residual 3.
This supplies a non-vacuous local-consistency/global-obstruction example.
These are known-answer mathematical fixtures, not empirical model findings.

## An epistemic diversity conjecture, not an identification result

Take the task of integer addition. A conventional algorithm, a reversible
or quantum circuit that encodes integers, and an LLM can all produce the
same sum. A classical implementation can simulate a quantum circuit; a
quantum computer can implement a classical reversible algorithm. Identical
answers do not reveal the internal mechanism, and different reported
reasoning need not reflect different internal mechanisms. The prototype
cannot access hidden states, identify quantum computation, infer model
lineage, or establish independence. If the observable distributions under
all admitted probes are identical, no classifier using those observations
can separate the systems better than its prior under that equivalence.

The narrower question for a future study is whether **specified, observable
representation transitions under matched probes** exhibit reproducible
obstruction patterns that distinguish selected task-performing procedures,
above ordinary within-system variation and baseline answer correctness.
Different signatures demonstrate a difference in the observed descriptions
under the chosen protocol, not independent errors or separate causal
lineage. Identical signatures cannot prove shared ancestry either.

Before any empirical study, propose a separate pre-registration that defines
the observations and chart/overlap construction independently of answers,
including units, missingness, and whether the translation assumption is
actually valid. Fix architecture-agnostic controls, known-answer baselines,
within-system variation, the candidate comparison, uncertainty, and failure
criteria before seeing outputs. Use blinded labels where possible and report
negative and inconclusive outcomes. No such protocol or run is authorized
by this proposal. Do not award standing or promote verification status from
these signatures. The synthetic examples in this document and tests are
public and excluded from any held-out evaluation.

Run `python -m pytest tests/test_representation_gluing.py -q` from the
repository root. The checks cover exactness, closed non-exact input, failed
closure, a triangulated annulus, gauge invariance, orientation/order,
coverage caveats, invalid inputs and an exhaustive small integer grid.
