---
status: reported
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  requested_by: deep-prasad
  date: "2026-12-28"
  limitation_origin: unknown
---

# Orbit 129 · When the obstruction survives forgetting the proof

[Registered design](../../../../prereg/PRE-6131.yaml) · [Result](../../../../results/RES-6131.yaml) · [Lean proofs](Bounds.lean) · [Semantic theorem](Tight.lean) · [Term audit](Audit.lean)

**Every two groups of inequalities can be matched. No single relabeling matches
all three.** Erase the proof, group boundaries, order, duplicates and variable
names. One certificate still has three simultaneous tight assignments and the
other has just one. Even an arbitrary bijection of the two solution sets is
impossible.

![Two six-cycles completed to a bipartite graph and a triangular prism, with tight assignments](Support.svg)

## One sharp bound, two ways to certify it

Give each of six vertices a natural weight. For every pair of distinct
vertices assume $w_i+w_j\le 2$. The all-ones vector attains the bound
$\sum_i w_i\le 6$.

Choose nine different inequalities, grouped into three perfect matchings.
Add the inequalities, counting each vertex three times. This gives
$3\sum_i w_i\le18$. Equivalently the nine selected edges have dual weight
$1/3$ each, so the certificate has weight one at each vertex. All four
proofs actually use the nine premises. A shorter proof could use just one
matching. The comparison concerns the certificates the proofs use.

| Group | Alder | Birch |
|---|---|---|
| First | ab, cd, ef | ab, cd, ef |
| Second | ac, be, df | ac, be, df |
| Third | af, bd, ce | ad, bf, ce |

Willow rewrites alder and maple rewrites birch with named intermediate
bounds and reordered groups and summands. The four proofs have the same
type. In contrast to [the occurrence example](https://github.com/DeepNeuron/open-recursion/pull/310),
there is no need to tell two copies of an identical derivation apart.

## Local agreement and the failed gluing

A patch retains two groups, all six variables and their incidence. It may
rename the variables by one permutation for both groups. The overlap of
two patches includes all six variables and the common group. A family of
maps glues only if it agrees there. We compare the two ordered group
positions inside each patch. The vertices and edge directions carry no
fixed names or orientation.

Any two disjoint matchings on six vertices form an alternating six-cycle.
For the displayed pair, the identity matches the first and second groups.
Swapping c with e and d with f matches first and third. Swapping d with f
matches second and third. These are witnesses of local existence.
Eliminating **all** possible compatible choices takes a stronger argument.

Forget the grouping, retaining the unordered set of constraints. Alder
forms the complete bipartite graph on {a,d,e} and {b,c,f}. Birch contains
the triangle a,c,d and the triangle b,e,f joined by three edges. A global
map would give an isomorphism of those graphs, even if we allowed arbitrary
permutation of the groups. Only one graph contains triangles.

### Forget even the graph

For the selected edges replace each inequality by equality. Now keep just
the set of solutions, or even its cardinality.

* In alder, a,d,e take a common value $t$ and b,c,f take $2-t$. The free
  parameter is exactly $t\in\{0,1,2\}$.
* In birch, walking along one edge changes $t$ to $2-t$. Returning after
  three edges forces $t=2-t$. All six weights are 1.

The odd cycle acts by reflection and its fixed point is 1. Both systems
have solutions. The obstruction is to transporting the entire family of
solutions. [Lean](Tight.lean) rules out even a coordinate function carrying
every alder solution to a birch solution, without assuming bijectivity.
[Audit.lean](Audit.lean) proves the parametrization and uniqueness.

**Where the difference disappears.** Tightness refers to the nine selected
inequalities. The alternating assignment with b and c both 2 violates
the omitted inequality bc. Requiring all fifteen tight constraints gives
only all ones on both sides. The common conclusion, the full feasible
region and the optimal value agree. There is no claim of invariance under
arbitrary abstraction, or of a new general result about graph theory.

## What the tools detected

[LeanDuet 66ce066](https://github.com/Liangebra/leanduet/tree/66ce066d101c3fde3da75b25260639c7a5f426b9)
recorded 41 reachable application events per proof and enough type
information to recover every selected inequality. Its native API returned
`argumentRecovery: not_performed`. All four projected assertion graphs
were `unresolved`. There was no native global obstruction decision.

Our [adapter](replay.py) follows the actual finish → pack → h input
paths and reads the endpoints from the structured inequality claims.
It never infers endpoints from source spans, theorem names or prose.
All six native statement comparisons passed. Both captures had identical
raw and projected bytes. The source channel reports partial coverage,
including eight unmapped identifiers per case. No term-to-source alignment
is assumed. Erasing object values and rule names, retaining ordered
proof-input structure and binder slots, leaves one shape.

| Pair | Local patch matches | Global permutations | PARALLAX |
|---|---:|---:|---|
| alder / willow | 9/9 | 72 | Identified |
| birch / maple | 9/9 | 12 | Identified |
| alder / birch | 9/9 | 0 | Separated |
| alder / maple | 9/9 | 0 | Separated |
| birch / willow | 9/9 | 0 | Separated |
| maple / willow | 9/9 | 0 | Separated |

Each of the 54 patch comparisons has six witnesses. [compare_support.py](compare_support.py)
encodes a variable as a leaf, an unordered inequality as a two-input
node, and the support as a root with nine interchangeable inputs. To fit
the [unchanged PARALLAX comparator](../comparison/compare.py) budget, mark
the two ends of an oriented edge and distinguish edges incident to each
mark. Minimize the canonical key over all 18 orientations. Isomorphisms
permute these choices. Conversely a pointed match induces an unpointed
match. A separate enumeration of all 720 vertex permutations confirms the
six decisions. The local and global counts are exhaustive for this panel,
not estimates of model performance.

## Replay from the repository root

Use Python 3.12, pytest and Lean 4.19.0. The Lean check uses Std and Lean.
It checks the selected pairs directly in compiled proof bodies, separately
from the Python projection. The original four bounds and the no-gluing
theorem use propext and Quot.sound. The arithmetic classification also uses
Classical.choice. No sorryAx is present. The metaprogram, extraction and
Python comparisons are outside the kernel proof.

```sh
d=research/parallax/orbit129/semantic
bash "$d/check.sh"
python -m research.parallax.orbit129.semantic.replay
python -m pytest tests/test_orbit_semantic.py tests/test_proof_comparison.py -q
```

For a fresh measurement use a trusted LeanDuet checkout at the revision
above. The extractor checks its input digests and creates a temporary Lake
project. No model, provider or Mathlib is needed. Use a fresh output path.

```sh
python -B "$d/extract.py" /path/to/leanduet out
python -m research.parallax.orbit129.semantic.replay out
```

The [capture](observations.json) includes both SHA-256 digests and the
compact input tables. The [registration](https://github.com/DeepNeuron/open-recursion/commit/497c7d51e4eceb3fb4e4e23eaf77e71f9d513d83)
preceded extraction. The source was public and designed for this test.
The result is an author report pending independent replay.

### Supplemental exhaustive check

Run `python -m research.parallax.orbit129.semantic.stress` to enumerate all
15 perfect matchings and all 80 unordered triples of pairwise edge-disjoint
matchings on these six vertices. Forgetting the decomposition leaves 70
distinct labeled edge sets. Ten have three tight assignments and each
admits two decompositions. Sixty have one assignment and each admits one
decomposition. PARALLAX and permutation enumeration give the same two
isomorphism classes. This is a post-registration graph check. The extra
supports were neither submitted as Lean proofs nor run through LeanDuet.
