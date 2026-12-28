# Every pair can run. Can all three?

**No.** A proof can have three disjoint, individually valid contractions
such that each pair can run and all three together form a cycle. There
are examples of every size n ≥ 3 where **every proper subfamily** works.
A fixed bound on how many contractions we test together will miss some
failures.

[LeanDuet discussion](https://github.com/Liangebra/leanduet/issues/129) · [Two-output study](https://github.com/DeepNeuron/open-recursion/pull/340) · [Registration](../../../../prereg/PRE-6135.yaml) · [Report](../../../../results/RES-6135.yaml)

## The six events

In [triangle](Panel.lean), three distinct proof occurrences u₀, u₁, u₂
are available from the start. Each v uses two of them. The final consumer
keeps all six results visible in fixed roles. Region A groups u₀ and v₀,
B groups u₁ and v₁, and C groups u₂ and v₂. Each region is connected.

| Region | First output | Second output | Must wait for |
| --- | --- | --- | --- |
| A | u₀ | v₀ = join u₀ u₂ | u₂ |
| B | u₁ | v₁ = join u₁ u₀ | u₀ |
| C | u₂ | v₂ = join u₂ u₁ | u₁ |

An atomic block releases both results together. Every dependency between
different steps is strict. Leaving a pair uncontracted **keeps both
events and all their edges**. It lets the first result appear early.

| Atomic pairs | One valid order before the final consumer |
| --- | --- |
| A, B | u₂ → A → B → v₂ |
| B, C | u₀ → B → C → v₀ |
| C, A | u₁ → C → A → v₁ |
| A, B, C | Impossible because A < B < C < A |

The obstruction is minimal in the number of nontrivial disjoint regions
and their member events. To escape every pair test takes at least three
regions, each with at least two events. The common final consumer is
outside those six events. If a composite retains early output availability
instead of imposing a common time, this example does not prohibit it.

## What Lean checks

* [Rings.lean](Rings.lean) uses n pairs with uᵢ → vᵢ and uᵢ → vᵢ₊₁
  (indices modulo n). Start at any omitted pair. Order the first events
  cyclically from there, release the chosen second events with their
  partners, then release the remaining second events and finish. With
  no gap, following predecessors would force every first event to have
  time at least m for every natural m. See `safe_iff` and `everyPair`.
* [Terminal.lean](Terminal.lean) gives a useful exception. Suppose every
  event in a region reaches one terminal producer inside the region and
  only that producer feeds outside consumers. Given a schedule of other
  disjoint blocks, delay the entire region to that producer's time.
  Incoming edges stay strict and the exterior sees the same release time.
  Such a region cannot be essential to a minimal failing family. Multiple
  uses of the terminal are allowed. The internal reachability hypothesis
  matters.
* [Precedence.lean](Precedence.lean) proves a general scheduling criterion
  for a bounded topological rank and finitely many disjoint selected blocks.
  It applies after the identity and port checks. The theorem concerns
  scheduling only.

## Finding the smallest conflict

Draw an arrow from A to B when an original dependency path **exits A**
on its first edge and eventually reaches B. A return to A creates a
self-loop. Follow the original edges through all other events, even those
in a candidate block. Never take a shortcut through a block merely because
its members might later be grouped.

The batch can run iff this graph has a strict order. Necessity follows
by tracking times along the path. The first edge increases time and each
later edge preserves or increases it. For sufficiency, space the ordered
blocks apart by more than the original rank range. Put every uncontracted
event after the latest block that reaches it, offset by its original rank.
This constructs all event times, including times between blocks.

The arrows between two remaining blocks are unchanged when another block
is left uncontracted. Therefore subfamilies give induced subgraphs, and a
shortest directed cycle gives a minimum-cardinality failing subfamily.
[diagnose.py](diagnose.py) finds one witness by breadth-first searches.
The finite shortest-cycle corollary and Python implementation are separate
from the kernel proof of the order criterion.

```python
from research.parallax.orbit129.rings.diagnose import minimum_failure

regions = [(0, 3), (1, 4), (2, 5)]
edges = regions + [(2, 3), (0, 4), (1, 5)]
assert minimum_failure(edges, regions) == (0, 1, 2)
assert minimum_failure(edges, regions[:2]) == ()
```

## Attempts to break the prediction

Two fresh LeanDuet captures of the five proofs matched byte for byte.
The original #340 batch function, quotient sorting, a direct search for
consecutive pairs in original linear extensions and an independent
reachability check agreed on all 48 subset choices. All five assertion
graphs stayed unresolved. These are external scheduling verdicts.

| Case | Subsets | Failed | Smallest conflict |
| --- | ---: | ---: | --- |
| triangle | 8 | 1 | All three |
| reverseRing | 8 | 1 | All three in reverse order |
| broken | 8 | 0 | None |
| shortcut | 8 | 2 | A and B, also their superset |
| square | 16 | 1 | All four |

For an independent census, pair six ordered vertices in all 15 ways.
Require the three internal forward edges. Vary the other twelve forward
edges freely. For each of 61,440 labelled instances, test all eight
subsets. Quotient sorting and original-vertex reachability agreed on
491,520 decisions. The latter adds reversible links inside selected
pairs and checks whether a strict edge can return to its source.

| Smallest failure | Instances |
| --- | ---: |
| Singleton | 39,268 |
| Pair | 3,262 |
| Triple | 16 |
| No failure | 18,894 |

Two further checks were exploratory. The 16 triple-only instances exactly
equal the set obtained by relabelling the triangle in all 720 ways and
keeping forward edges only. The shortest-cycle diagnostic matched the
minimum size in all 61,440 instances and each returned witness actually
failed. This census fixes the forward order and the connected pairs.
The counts are not estimates of prevalence in real proofs.

## Replay

From the repository root, use Python 3.12 and Lean 4.19.0 on PATH.

```sh
d=research/parallax/orbit129/rings
bash "$d/check.sh"
python -m research.parallax.orbit129.rings.replay
python -m pytest tests/test_orbit_rings.py -q
```

The quick replay uses the compact [observations](observations.json).
For fresh evidence use a trusted [LeanDuet checkout](https://github.com/Liangebra/leanduet/tree/9557610c428bfeb0db3030be4f7979d5b3cf86f6)
and the exact [cut.py from #340](https://github.com/DeepNeuron/open-recursion/blob/6d0b115038f6abea77ac9c8ee9a29c4c05fd2c6b/research/parallax/orbit129/multioutput/cut.py).
The adapter verifies the pins before using those sources. Use a new output
directory.

```sh
python -B -m research.parallax.orbit129.rings.extract /path/to/leanduet out
python -B -m research.parallax.orbit129.rings.replay out /path/to/cut.py
```

[Audit.lean](Audit.lean) reads compiled binding indices separately from
the Python projection. Substituting u₀ for u₂ at v₀ in a temporary copy
left a valid proof but failed this audit. The five panel terms have empty
axiom reports. The general proofs use standard Lean axioms. The kernel
does not certify the meta audit, the extractor, Python or the validity of
a proposed typed rewrite. All results here are author-run.
