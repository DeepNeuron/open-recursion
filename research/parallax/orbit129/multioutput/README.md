# Can a contraction return two proofs and preserve sharing?

[LeanDuet #129](https://github.com/Liangebra/leanduet/issues/129#issuecomment-8163005548) · [Liangebra's inspector](https://github.com/Liangebra/leanduet/pull/182) · [Producer partitions](https://github.com/DeepNeuron/open-recursion/pull/337) · [Plan](../../../../prereg/PRE-6134.yaml) · [Result](../../../../results/RES-6134.yaml)

**Yes, provided the two outputs keep a joint account of their sources.**
For a single atomic step there is also an ordering condition. A dependency
path cannot leave the region and then re-enter it.

## Liangebra's example

In the [Round 2 packet](https://github.com/Liangebra/leanduet/releases/download/v0.1.0-alpha.1/LeanDuet_Orbit129_Round2.zip),
`shared` proves an inequality by transport through a wrapper w. The final
conjunction also asks for w itself. A single-output edit that deletes w
would leave an exterior use dangling. Liangebra suggested exposing w as
a second output. We tested that suggestion on the released proof ports.

1. Give slot 0 to the endpoint and slot 1 to the exported equality.
2. Route every exterior occurrence separately, keeping its consumer,
   role, argument index, position and evidence. Both uses in `double`
   must survive even though they have the same consumer.
3. Keep the original graph as evidence. When tracing the two output
   roots in order, assign each new producer a class and reuse it for
   every subsequent occurrence. At the input boundary, fix the original
   producer identities. Include the roots themselves in this convention.

| Prior case | Endpoint consumes exported wrapper? | Exterior uses of wrapper | Two outputs cover the cut? |
| --- | --- | ---: | --- |
| shared | yes | 1 | yes |
| separate | no | 1 | yes |
| repeated | yes | 2 | yes |
| double | yes | 2 | yes |

The endpoint's hidden `Eq.mpr` argument 2 and slot 1 must refer to the
same class in `shared`. In `separate`, slot 1 must **stay distinct**.
Both cases have legitimate two-output descriptions. Replacing one with
the other fails a comparison that preserves sharing. Reset the class
dictionary between outputs and their separate signatures agree.
These four cases are retrospective checks. The inspector in #182 is for
one output. All multi-output decisions here come from our external code.

## A stronger test with the same boundary

[Panel.lean](Panel.lean) constructs three independent occurrences x, y, z
of the same equality wrapper. Two applications of the same rule each
consume all three. Keep the conjunction positions and rule arguments rigid.

| Case | Left inputs | Right inputs | Left positions in right order |
| --- | --- | --- | --- |
| oak | xyz | xyz | 123 |
| ash | xyz | xzy | 132 |
| elm | xyz | yxz | 213 |
| fir | xyz | yzx | 231 |
| yew | xyz | zxy | 312 |
| bay | xyz | zyx | 321 |
| birch | zyx | yxz | 231 |

The first six have **one crossing signature, one pair of local signatures,
six joint signatures**. Even the two support sets overlap completely.
For each case we compare all five incoming and two outgoing port records,
including the original evidence paths, sorted by consumer and position as
registered. This fixes enumeration order while preserving argument order.
The three wrapper inputs and two rule heads are the five incoming ports.

A simultaneous relabelling identifies birch with fir. In `twice`, the same
application feeds both conjunction arguments. Its two individual signatures
agree with oak's. The joint root classes differ. The joint traversal, all
six wrapper relabellings and the existing PARALLAX graph canonicalizer
agree on all 64 ordered comparisons, including reversals and self-pairs.

Given these local views, the missing datum is a permutation. Six choices
need **three fixed bits**. [Matching.lean](Matching.lean) checks that the
left-to-right coincidences recover the case, provides an injective
three-bit code and rules out every map into four codes. This is a bound
for the six cases under the stated information. Original occurrence
pointers can already encode the matching.

## Two ways to create a cycle

In `Reentry.chain`, u feeds an exterior bridge t which feeds v. The
conjunction uses u and v. Both external uses of u can be routed, yet
an atomic block producing u and v would have to run before and after t.
Include the bridge in the region, or keep separate stages.

[Atomic.lean](Atomic.lean) proves the exact criterion for one region of
a DAG with a bounded natural topological rank. An atomic schedule has
one time for all events in the region and strict increase on every edge
except those internal to the region. Such a schedule exists iff no path
exits and returns. For sufficiency, put exterior descendants after the
block and all other exterior events before it, preserving order in each
part. A return path contradicts strict increase.

The finite cross-check considers each subset of forward edges on one to
five ordered vertices and each nonempty region, including singletons.
Exterior reachability and a separate cycle test on the quotient agreed
on all 32,767 graph/region pairs. **7,434** contractions produced cycles.
These are labelled enumeration counts, without any sampling interpretation.

**Post-registration batch control.** Let events 0 and 1 each feed both 2
and 3. Group 0 with 2, and 1 with 3. Each group can contract alone. Together,
0 → 3 requires the first block to precede the second and 1 → 2 requires
the reverse. [Together.lean](Together.lean) proves all three statements.
The batch checker tests the joint quotient. Grouping the two sources
together and the two sinks together succeeds.

## Proof boundary

[Identity.lean](Identity.lean) treats site alignment as given. Sites include
roots, hidden use paths and fixed anchors. On the used producer sets,
one bijection transports every site iff equality of sources is preserved
and reflected within and across views. Map each producer via any site
that uses it. Equality makes the choice immaterial and reflection prevents
a merge. The result works for any number of views. Exterior routing also
requires an exported slot with the right origin for every crossing use.

The graph criterion assumes trusted complete evidence, a fixed interface
and an exterior root. The Python adapter constructs a read-only derived
view with the original incidence and virtual trace, and verifies a candidate
against that snapshot. It does not modify LeanDuet or replace the kernel
term. Displayed types here are checks on this controlled panel. They do
not establish general type, scope, dependent-context or rule equivalence.
The generic Type-valued pair in Matching verifies a transport value law.
That law alone does not certify occurrences. All nine native assertion
graphs remained unresolved. No mathematical argument decisions follow.

## Replay

Use Python 3.12 and Lean 4.19.0 from the repository root.

```sh
d=research/parallax/orbit129/multioutput
bash "$d/check.sh"
python -m research.parallax.orbit129.multioutput.replay
python -m pytest tests/test_orbit_multioutput.py -q
```

For a fresh run use a trusted LeanDuet checkout at
[`9557610`](https://github.com/Liangebra/leanduet/tree/9557610c428bfeb0db3030be4f7979d5b3cf86f6)
and the unpacked Round 2 packet directory containing ports0.json.

```sh
python -B -m research.parallax.orbit129.multioutput.extract /path/to/leanduet out
python -B -m research.parallax.orbit129.multioutput.replay out /path/to/packet
```

The quick run uses compact incidence slices with case-local integer
references. Fresh replay checks the full boundary before path compression,
the archived projection digests and all six fresh raw/port file digests.
Two author-run captures agreed byte for byte. The original compact replay
passed integer keys to the string-keyed canonicalizer. Converting the keys
to strings at that adapter fixed execution on unchanged evidence.

[Audit.lean](Audit.lean) separately checks the nine compiled terms by binder
index. Swapping the last two arguments of oak's second output in a temporary
copy compiled and failed the audit. The script prints the axiom dependencies.
The kernel proofs do not cover the meta audit, Python or native extraction.
