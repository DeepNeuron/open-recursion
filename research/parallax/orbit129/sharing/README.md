# Which uses came from the same producer?

[LeanDuet #129](https://github.com/Liangebra/leanduet/issues/129) · [Boundary inspector #182](https://github.com/Liangebra/leanduet/pull/182) · [Registration](../../../../prereg/PRE-6133.yaml) · [Result](../../../../results/RES-6133.yaml)

Suppose a contraction hides two applications of the same proof rule.
A later reader asks whether two particular arguments came from the same
application. What must the derived view keep?

**Keep enough to reconstruct the partition of aligned uses by producer,
including any identities that must stay fixed.** For a surviving producer,
add a labelled reference site (an anchor) to its class. A class with no
anchor can be renamed freely, provided the renaming is consistent everywhere.
If the original DAG is available by reference, a stable pointer and a checked
map back to its sites may already supply everything.

## The smallest example in this panel

In [Panel.lean](Panel.lean), two distinct proof lets establish X via the
same expression, `seed h`. Call them x and z. A four-argument rule uses each
twice. A final conjunction uses the output twice. Use indices are rigid.

| Proof | Inputs | Incoming list starts at | Position sharing with 1 | Exact report |
| --- | --- | --- | --- | --- |
| oak | xxzz | x | 2 | A |
| fir | xzxz | x | 3 | A |
| ash | xzzx | x | 4 | A |
| elm | zzxx | z | 2 | B |
| yew | zxzx | z | 3 | B |
| pine | zxxz | z | 4 | B |

**PRE-6133 was refuted.** We predicted one exact report. LeanDuet at
[`9557610`](https://github.com/Liangebra/leanduet/tree/9557610c428bfeb0db3030be4f7979d5b3cf86f6)
returned two. We compared the entire `inspect_cut` dictionaries, including
evidence and list order. In this projection the event traversal visits
the first argument's producer first. Only the order of incoming rows
changes. Sorting those rows by consumer and position yields one report.
As a separate post hoc control, for **each** of the 24 fixed event orders,
all six reports agree. Neither diagnostic changes the registered score.
Treat traversal order as an observation here, never a stable identity contract.

The six cuts are closed with two retained occurrences each. There is one
unfolded input shape. In the seventh case, `escape`, the second conjunct
uses x directly. The inspector reports one escape and one retained use.
This supports Liangebra's distinction. Closure protects untouched exterior
ports when replacing one output. It does not decide which interior sharing
is relevant to a comparison. The full projections retain that evidence.
All seven projected assertion graphs were unresolved.

For any one exact report, **three possibilities remain**. Record which
of 2, 3 or 4 repeats the first source. Two Boolean flags for 2 and 3
suffice. Both false means 4. [Balanced.lean](Balanced.lean) proves
that every one-bit encoder collides inside either first-source group,
that partner equality is precisely equality up to swapping x and z,
and that the first source plus the two flags recovers the whole row.
If the order clue is discarded and x is independently anchored to the
first definition, all six rows are distinct and need three fixed bits.
That anchor is a supplied correspondence, not inferred from display names.

## Why the criterion is exact

[Sharing.lean](Sharing.lean) takes a fixed set I of aligned sites and a map
p from I onto the producers observed there. Include every relevant use,
even repeated arguments of one consumer, and the aligned anchors. Compare
two sources p and q using

    p(i) = p(j)  ↔  q(i) = q(j)    for every i, j.

* `complete` and `uniqueMap` prove this is equivalent to a single bijection
  of used producers taking p(i) to q(i), necessarily unique. Pick any use
  of a producer to define its image. The forward implication makes that
  independent of the choice. The reverse implication prevents merging.
* `minimum` permits arbitrary background evidence B and summary S. Within
  each fixed B, equal S can safely imply a renaming exactly when B and S
  together decode every same-source question. This characterizes the
  coarsest sufficient information. There is no mandated file format.
* `glue` and `representatives` show how to combine two known partitions.
  Record the partial one-to-one matching of classes that share an identity
  across the two regions. One representative per class suffices to check
  the links. Record only positive links if the matching is known complete.
  Missing evidence must remain unresolved.

For example, split `ab|ab` and `ab|ba` at the bar. Each half has two
singletons. The first half forces the identity, the second forces a swap
(`splitFails`). If both sides use the same two producers, one bit selects
the matching. If either class may be fresh, there are seven matchings
(one empty, four single links, two complete), requiring three fixed bits.
The test suite enumerates these seven. These are observations of two
regions, not permission to erase an escaping producer.

More generally, for a fixed background b let M(b) count realizable joint
partitions compatible with b. For finite nonempty M(b), the exact fixed-width
cost is ⌈log₂ M(b)⌉ bits given a shared codebook. Fewer codes collide,
and indexing the possibilities suffices. With m and n known classes,
if every overlap is allowed, matching k pairs gives
C(m,k) C(n,k) k! possibilities. Sum over feasible k. This counting argument
is separate from the Lean proofs. Types or known disjointness can lower the cost.

## Applying it to a contraction

1. Check closure on the original projection as in #182. Retain a shared
   interior producer as an explicit additional output or decline deletion.
2. Declare the use sites the comparison will still answer questions about.
   Preserve a map to those sites, including virtual sites for hidden uses.
   For exterior-only questions, a closed edit preserving all those ports
   and IDs can require **zero** extra sharing information.
3. In a shared source namespace, record anchors first, then scan aligned
   sites in order. Give each unseen producer the next class number and
   reuse that number on repeats. Across independently numbered regions,
   retain cross-region links or use the authoritative graph to recover them.
   Raw positions are local to a snapshot.
4. Check rule, role, type, scope, multiplicity and output obligations
   separately. No claim here establishes the site alignment, licenses a
   rewrite, recovers unobserved producers, or resolves mathematical argument
   identity. A hidden use without a site cannot be recovered by partitioning
   the remaining sites.

## Replay

From the repository root with Python 3.12 and Lean 4.19.0 on PATH:

```sh
d=research/parallax/orbit129/sharing
bash "$d/check.sh"
python -m research.parallax.orbit129.sharing.replay
python -m pytest tests/test_orbit_sharing.py -q
```

For a fresh run use a trusted checkout of the LeanDuet revision above and
a new output directory. No Mathlib dependency for this panel.

```sh
python -B -m research.parallax.orbit129.sharing.extract /path/to/leanduet out
python -B -m research.parallax.orbit129.sharing.replay /path/to/leanduet out
```

[Observations](observations.json) retain class indices and payload digests.
The quick run trusts these observations. Fresh replay recomputes them and
checks both raw and projected file hashes. Two author runs matched byte for
byte. The unchanged PARALLAX canonicalizer on the simplified panel and
explicit permutations agreed on the three free and six anchored classes.
For words of length 0–5 over three symbols with 0–3 initial symbols fixed,
all 265,720 ordered within-setting comparisons agreed. These are exhaustive
finite checks, not independent samples.

[Audit.lean](Audit.lean) checks bound-variable indices in the seven compiled
terms separately from Python. In a temporary copy, swapping oak's middle
two arguments still compiled and failed this audit at the third let.
The audit is metaprogramming. The kernel theorems assume site maps and do
not verify the extractor or the comparator. The axiom report lists only
standard Lean axioms where needed. The balanced examples and bit bounds
have empty axiom reports.
