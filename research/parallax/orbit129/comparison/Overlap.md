---
status: proposed
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  requested_by: deep-prasad
  date: "2026-12-28"
  limitation_origin: unknown
---

# When local proof matches disagree globally

This note supplies a counterexample for the [comparison protocol](README.md).
It also specifies the extra hypotheses needed to compare two observers by
subtracting cohomology classes. The final section is a separate example of
changing logical semantics.

## What two observers can compare

An observer specifies a channel, a resolution, a vocabulary and which
relations it preserves. Think of a source reader who sees two adjacent
assertions and a tracer that can localize only a block. First map both
descriptions to a declared common structure. For instance, aggregate the
reader's two observations to the block and retain the boundary inputs and
outputs. Agreement there leaves the finer attribution open.

For a fixed cover, let $A(U)$ and $B(U)$ be the restricted structures on
a region $U$, with boundary ports. Regions are substructures closed under
incidence, with every vertex, use and binding relation covered. Regard a
use as an object with endpoints, so repeated uses can be distinguished.
Require corresponding regions on both sides. A local section is an
isomorphism respecting those regions and their subregions in both
directions. Restriction must commute with further restriction. Arbitrary
graph matches need not have this property.

Two sections have the same **germ** at a point if their restrictions agree
on some common smaller neighbourhood of that point. This requires a
specified topology or neighbourhood system. Merely having the same rule
name says very little about the germ.

For the ordinary substructure cover above, compatible maps glue uniquely.
Choose the value of each object in any region containing it. Agreement
on pairwise overlaps makes the value independent of this choice. The
inverse maps agree too, giving a bijection. Each relation is preserved
because some region covers the entire incidence. If a use is omitted from
the cover, this proof fails. A single incompatible choice of local maps
does not establish an obstruction. All admissible choices must fail.

In the general finite case, keep one variable per patch with its allowed
maps as domain. Impose equality of restrictions on each overlap, including
the boundary. Empty local domains, incomplete evidence and an unsatisfiable
system of otherwise possible local matches are three distinct outcomes.

## A computable difference between observer classes

Assume a common nerve $K$ and exactly two interchangeable local labels
per patch. After all semantic typing, the remaining relabellings act
freely and transitively by $\mathbb F_2$ and the only constraints are
transport on overlaps. Each overlap has a single swap bit in each
description, $a_{ij}$ and $b_{ij}$. On every **filled** triangle check

$$
a_{ij}+a_{jk}+a_{ki}=0,\qquad b_{ij}+b_{jk}+b_{ki}=0.
$$

All sums here are modulo two. A failure is invalid transition data.
For valid data, the two cocycles define classes in the same
$H^1(K;\mathbb F_2)$. A translation by patch flips $s_i$ must satisfy

$$
s_j+s_i=d_{ij},\qquad d=b-a.
$$

Thus the obstruction is $[d]=[b]-[a]$. Relabelling either observer adds
a coboundary and leaves this class unchanged. Its vanishing is necessary
and sufficient **in this model**. Summing the equations around a cycle
cancels every flip. Conversely choose one initial flip per component,
propagate along a spanning tree, and check all remaining edges. Each failed
edge gives a cycle with odd parity. A tree alone cannot exhibit this
obstruction. Equal nonzero classes admit a translation even though neither
observer admits a globally consistent numbering relative to zero.

This calculation uses the cohomology of a specified nerve. It makes no
identification with an ambient space's cohomology. Larger symmetry groups,
fixed labels, correlated ambiguities or differing observer vocabularies
require their own compatibility problem. Subtraction can be undefined.
For example, fixing a label can forbid a needed swap even on a tree.
Returning to the full constraint problem avoids treating a coarse zero
class as a certificate of detailed agreement.

## A hollow triangle inside a directed acyclic proof

Take layers $X,Y,Z$, each with two same-coloured occurrences indexed by
a bit. Different layers have different colours. One perfect matching runs
from $X$ to $Y$, one from $Y$ to $Z$, and one directly from $X$ to $Z$.
An edge with bit $e$ sends $i$ to $i+e$. A fixed conclusion consumes both
$Z$ occurrences in symmetric roles. Its map extends uniquely from the
map on $Z$ when each use follows its producer.

Use three patches centred on the layers. A patch records its layer and
the two ports on each incident interface, attaching each port to its local
occurrence. Neighbours share the interface ports. There is no triple
intersection. Attach the conclusion inside the $Z$ patch. Equivalently,
split each dependency into two half-edges meeting at one shared port.
This subdivision recovers the full edge on gluing and preserves typed
isomorphism. The patch nerve is a hollow triangle even though every
dependency points forward.

Compare the three bits in order $XY,YZ,XZ$.

| First | Second | Local matches | Global result |
|---|---|---|---|
| 000 | 110 | All three | Flip the middle layer |
| 000 | 001 | All three | Impossible, the two paths from X to Z disagree |
| 100 | 010 | All three | Both classes are odd, flipping the middle layer works |

In the second row the direct dependency and the two-step dependency of
each $Z$ come from the same $X$ on one side and different occurrences on
the other. Forgetting occurrence identity hides exactly this distinction.
Reversing the last edge to traverse an undirected loop is a comparison of
labels, never a reversed proof dependency.

[Overlap.lean](Overlap.lean) proves that the three flip equations have a
solution exactly when the two loop bits agree. Its axiom report is empty.
[compare.py](compare.py) builds all eight typed DAGs and checks all 64
ordered pairs by full graph isomorphism, independently of the parity
formula. There are 32 matches and 32 obstructions. This is an exhaustive
check of a finite construction. It gives no frequency estimate for Lean
proofs. The Lean theorem concerns the equations only.

## What changes if the logic changes?

Consider a separate, deliberately small semantics. Let a fixed classical
index range over $D=\{0,1\}$. Assign each atomic $P(i)$ a subspace $P_i$
of $\mathbb C^2$. Interpret conjunction as intersection and disjunction
as linear span. **Define** the finite existential as the join of the two
subspaces and the universal as their meet. State-dependent probabilities
are a further operation, obtained by the corresponding projections.

Let $P_0,P_1$ be the orthogonal coordinate rays and $R$ the ray through
$(1,1)$. The existential evaluates to the whole space and the universal
to zero. In a unit state along $R$, the existential is certain while each
individual test has probability one half. A classical mixture can produce
those same probabilities. They alone establish no quantum distinction.

A sharper test compares the scope of an independent condition $R$.

$$
R\wedge (P_0\vee P_1)=R,\qquad
(R\wedge P_0)\vee(R\wedge P_1)=0.
$$

The two coordinate rays span the plane. Neither intersects the diagonal
ray except at zero. Hence moving the condition through this finite
existential changes its value. The coordinate propositions alone lie in
a Boolean context. Adding the incompatible diagonal ray prevents any
faithful translation into a Boolean algebra preserving these meets and
joins, since distributivity there would identify $R$ with zero.
This is an algebraic obstruction. No cohomology class has been assigned
to it here.

[Scope.lean](Scope.lean) checks the scope inequality and proves that every
meet- and join-preserving map from this five-element fragment into a
distributive target identifies the diagonal with zero. It uses explicit
operation tables. The geometric identification with subspaces and the
probability calculation above are mathematical explanations outside Lean.

The state can be a superposition in a given basis. The quantifier here
is an operation on propositions. A theory of superposed existence would
need additional semantics for objects, identity, witnesses and observation.
Quantification over predicates would also require choosing the admissible
predicate domain. Hardware alone settles none of those choices. In the
comparison protocol, record the logic and allowable rewrites before
deciding that moving a quantifier is merely presentational.

### Background and scope

* [Stacks Project, First cohomology and torsors](https://stacks.math.columbia.edu/tag/02FN)
  gives the general background on local choices and first cohomology.
* [Abramsky, Mansfield and Barbosa](https://arxiv.org/abs/1111.3620)
  study cohomological obstructions to global sections in contextuality.
  Their general obstruction has different completeness guarantees.
* [Quantum Logic and Probability Theory](https://plato.stanford.edu/entries/qt-quantlog/)
  describes the projection lattice and states.
  [Ozawa](https://arxiv.org/abs/2002.06692) discusses the choices involved
  in interpreting bounded quantifiers in quantum set theory. The finite
  example above stipulates its own domain and operations.
