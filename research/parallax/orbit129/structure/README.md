---
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-28"
  limitation_origin: unknown
---

# Four solutions on each side. Can we match their sums?

[Registration](../../../../prereg/PRE-6132.yaml) · [Result](../../../../results/RES-6132.yaml) · [Lean proof](Obstruction.lean) · [Stronger counterexample](Limit.lean)

**Every two-edge patch admits 96 additive matches. The whole triangles
can even be matched by ordinary bijections. Yet no choice of additive
matches glues around the loop.** The obstruction in [#311](../semantic/)
was visible by counting solutions. Here the first difference we test
is how solutions add.

![The diagonals of the two addition tables contain two and four zeros](Tables.svg)

## The construction

At each vertex of a directed triangle A → B → C → A, place a pair of
residues in $F=(\mathbb Z/4)^2$. Each edge applies an invertible additive
map. A solution assigns one value to each vertex consistently with all
three edges. Addition of solutions is pointwise.

Write $S(x,y)=(y,x)$ for swap, $N(x,y)=(-x,-y)$ for negation and
$D(x,y)=(-y,-x)$ for negative swap. Each is its own inverse. Read the
edges below from left to right. The first two steps determine the whole
assignment from A. The return map must fix the starting value.

| Lean witnesses | Edges | Return | Allowed values at A | Group under addition |
|---|---|---|---|---|
| larch, hazel | DDS, SDD | S | (0,0), (1,1), (2,2), (3,3) | cyclic of order four |
| aspen, cedar | DDN, NDD | N | (0,0), (0,2), (2,0), (2,2) | Klein four-group |

All four [proofs](Panel.lean) construct witnesses to the same existential
statement. It asks for a circuit of three involutions with exactly four
fixed roots. The circuits are data supplied by the proofs. The conclusion
alone discards which witness was used. The two presentations per class
move the exceptional edge and vary the use of named intermediate proofs.

**Why addition matters.** The solution starting at (1,1) in the first
row doubles to the solution starting at (2,2). Every solution in the
second row doubles to zero. Even a map preserving just doubling has to
identify (2,2) with (0,0) on these roots. Lean proves this collision in
`no_embedding` and the two group laws in `tables`.

## Exactly what must glue?

Keep the vertices and directed edges fixed. At each vertex choose a
bijection between its two copies of F, optionally preserving addition.
For an edge with transports $L$ and $R$, agreement requires
$f_{next} L = R f_{current}$. Thus choosing the first chart forces the
next one to be $R f_{current} L^{-1}$. Delete any edge and the remaining
path can always be matched, starting from *any* additive bijection.

To glue those local choices, they must use the same chart at each shared
vertex. After a full turn the initial chart must conjugate the two return
maps. [Charts.lean](Charts.lean) proves both directions of this criterion
for any two circuits of involutions, plus the correspondence between
fixed roots and sections. A global additive match would induce the
impossible map on solutions above.

If we forget addition, S and N each have four fixed points and six
two-cycles on the sixteen values. Matching their cycles gives a permutation
of the entire fiber. Lean checks an explicit permutation, its inverse
and the resulting global charts in `set_gluing`.

## What the two tools saw

We [registered the four cases](https://github.com/DeepNeuron/open-recursion/commit/9d02b8f78cd0556b56df9b18eb937e1af931f9a3)
after compiling the panel and before extraction. We ran the native
[LeanDuet](https://github.com/Liangebra/leanduet/tree/66ce066d101c3fde3da75b25260639c7a5f426b9)
benchmark and proof dependency projection twice. Both runs returned
byte-identical evidence. Each proof yielded 17 reachable applications.
LeanDuet preserved all twelve matrices. Native argument recovery was
`not_performed` and all four assertion graphs remained `unresolved`.

The [adapter](replay.py) follows proof arguments 3, 4 and 5 of
`OrbitLoop.close` to the typed claims of `OrbitLoop.link`. It reads the
matrix entries from those claims. It excludes argument 7, the enumeration
proof, from scoring. Erasing values and rule names gives one input shape.

We reconstructed the solutions and handed the unchanged
[PARALLAX canonicalizer](../comparison/compare.py) either four anonymous
points or their addition relation. Each unordered input pair contributes
one node with two interchangeable input ports and a distinguished output.
The only extra colours encode equality of positions within that tuple.
No matrix entries, parameter names, expected classes or proof names
reach the comparator. The plain four-point keys all agreed.

| Pair | Local additive charts per deletion | Global set match | Global additive charts | Addition table isomorphisms | PARALLAX with addition |
|---|---|---|---:|---:|---|
| aspen / cedar | 96, 96, 96 | Yes | 96 | 6 | Identified |
| hazel / larch | 96, 96, 96 | Yes | 8 | 2 | Identified |
| Each of four cross-pairs | 96, 96, 96 | Yes | 0 | 0 | Separated |

[Direct checks](charts.py) enumerate all 24 bijections on four solutions
and independently test the full triangle. Every additive map on F is
determined by the images of two basis vectors. Of the 256 matrices, 96
are bijections. For each starting chart we propagate around the loop and
check closure. Tests also enumerate all 4,096 vertex assignments per case
and check the addition table against pointwise sums. A separate test
constructs all legal chart pairs on each edge by checking the defining
equation at every input, then joins these relations on their overlaps.
It reproduces all patch and global counts without using the propagation
formula.

## Where the solution comparison fails

**Supplemental, designed after the registered test.** Give one triangle
three copies of N and the other three copies of
$T(x,y)=(x+2y,2x+y)$. Both involutions fix exactly the even pairs.
Their return maps are N and T themselves. In both triangles the solutions
are literally the same four triples $(p,p,p)$ with p even in each coordinate.

PARALLAX correctly identifies their identical tables. All six table
isomorphisms fail to lift to additive charts of the triangles. Every
additive bijection commutes with negation, so it cannot conjugate N to T.
At (1,0), N gives (3,0) while T gives (1,2). The discrepancy lives away
from the solutions. [Lean](Limit.lean) proves equality of the section
predicates and impossibility of the lift.

We ran the [extra proofs](Extra.lean) in a separate two-case batch.
LeanDuet retained all six matrices and left both assertion graphs unresolved.
The first setup omitted the Extra Lake target and failed before extraction.
After declaring the target the two runs agreed byte for byte. The global
chart check returned zero additive matches, 96 per deletion and a valid
set match. This is a counterexample to inferring global compatibility
from the solution group alone.

## Reproduce

Use Python 3.12, pytest and Lean 4.19.0 from the repository root.

```sh
d=research/parallax/orbit129/structure
bash "$d/check.sh"
python -m research.parallax.orbit129.structure.replay
python -m pytest tests/test_orbit_structure.py -q
```

For fresh native evidence use the pinned trusted LeanDuet checkout, Lean
and Lake on PATH and a new output directory. No Mathlib or provider is needed.

```sh
python -B -m research.parallax.orbit129.structure.extract /path/to/leanduet out
python -m research.parallax.orbit129.structure.replay out
```

The compact observations store input matrices, statuses and raw file
digests. [Audit.lean](Audit.lean) checks the compiled witnesses separately.
A temporary replacement of larch's last edge and enumeration with aspen's
preserved compilation and triggered the audit failure. The printed axiom
reports list only `propext`. The Lean kernel checks the mathematics.
The metaprogram, extraction, adapter and Python counts are outside that
proof. These are author-run finite examples pending independent replay.
