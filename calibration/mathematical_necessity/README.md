---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-31'
  limitation_origin: unknown
---

# The Geometry of Mathematical Necessity

Imagine two controls, A and B, and a light that flashes when a beam returns
home. A prisoner wants to keep a short record of each experiment. Can two
records be joined to predict what would happen if the experiments were
performed back to back?

[Try the switch](explorer.html) by saving the page locally. Start with B
and the empty experiment. Both light the detector. Insert each between
two As. Only ABA lights it. Recording the outcome lost something essential
about what B **does**.

[Self-Discovered Physics](https://github.com/DeepNeuron/open-recursion/pull/452)
found that reusing distance reduced the degree of a timing equation.
[ANABASIS-009](../../research/anabasis009/README.md) compared machines
with and without replay. Here we ask which operation *every* successful
way of combining experiments must preserve, even with unlimited storage.

## The contract that makes necessity meaningful

Let E(w) be a record for a finite string of actions w, with ε the empty
string. Require two functions on records, with no size or runtime limit.

- Read E(w) to recover the final light exactly, starting from home.
- Combine E(u) and E(v) to obtain E(uv) for any two strings.

Under these assumptions **every exact solution projects onto the same
ten-element operation**. The operation is the dihedral group of the
pentagon, in execution order. The search receives no group, angle,
coordinate, number of ports, permutation or multiplication table. It
constructs an operation new to this observer. The mathematics is known.
We give the observer reusable fragments, concatenation of actions, a
reset, stable binary feedback and a search for substitutions that fail.

Remove the second requirement and five running positions suffice for
streaming from home. Keep the entire string and ordinary concatenation
also works. Even the latter has a map onto the ten effects. Necessity here
concerns what the record must preserve, independent of how it is encoded.
It does not force an explicit table, a particular notation or a new
primitive in the observer's implementation language.

## Discovery from one bit

[The synthetic fixture](fixture.py) has five ports. Control A routes a
beam to the next port, B reflects the port about home. We stipulate ideal
discrete routing. No physical apparatus was measured. The observer can
reset to home, run a finite string and read the final detector only.

[The search](discover.py) begins with all 15 strings of length at most
three. It groups fragments by their current experimental answers. For
each fragment and its representative it tries putting another fragment
before or after both inside an existing test. A discrepancy adds a test
to the whole bank. The following are all six repairs, in discovery order.

| Classes before | Pair initially treated alike | Separating experiment, with a hole □ |
|---:|---|---|
| 2 | AA, A | AB□ |
| 3 | B, ε | AB□A |
| 5 | AB, A | □A |
| 7 | BA, AA | A□ |
| 8 | AAA, AA | □AA |
| 9 | BAA, AA | AB□AA |

To invent the product of two remaining classes, execute their representative
strings consecutively and find the class with those answers. Check closure,
associativity and agreement with all recorded probes. The run used 463
distinct readings of length 0 through 10. The table has ten classes and
60 of the 100 ordered pairs change class when reversed. It predicts all
**129,024** strings of lengths 11 through 16 correctly. These are exhaustive
synthetic checks on a separate length range.

## Why richer pattern counts still fail

Imagine retaining the number of occurrences of every ordered subsequence
of length at most k. Gaps are allowed. The observer may apply any function
to these exact counts. This is [k-binomial equivalence](https://arxiv.org/abs/2001.11732).

**For every fixed k**, even this observer can be made wrong. Start with
U = B and V = AB. Replace the pair simultaneously by UVB and VUB, k times.
Then append the same number of As to both so the first ends at home.

1. Swapping U and V preserves one more order of counts when they already
   agree through the previous order. Matches crossing the join use shorter
   patterns on both sides. Matches on one side simply exchange places.
   A common suffix preserves the equality.
2. The two effects remain reflections with different offsets. Each round
   takes distinct offsets i and j to the two opposite differences modulo
   five. These are still distinct. The final common suffix therefore makes
   exactly one light flash.

[Patterns.lean](Patterns.lean) and [Necessity.lean](Necessity.lean) prove
this for arbitrary k. The quantifier matters. For bounded string length a
large enough k can recover the full input. A streaming observer can also
track order without counting patterns.

## The universal requirement

Represent a motion by an offset and a direction sign. Acting on slot x
gives i + s x modulo five. Running (i,s) and then (j,t) gives (j + t i, t s).
The physical model uses this arithmetic only for the independent proof.

[Ring.lean](Ring.lean) proves that two fragments give the same light in
every surrounding experiment exactly when their motions agree. To see
why, start at slot 0 or 1 and append enough turns to send one result home.
The two starting slots determine the whole motion. Every motion is reachable.

If E(u) = E(v), the combination rule lets us replace u by v inside any
experiment without changing the light. Hence the record has a well-defined
projection onto motions. This projection respects the operation on all
reachable records and hits every motion. This is the concrete
[syntactic monoid](https://arxiv.org/abs/1504.02694) argument. We assume
no associativity on unused records.

[Learned.lean](Learned.lean) checks the **literal extracted table**, key
indices, detector bits and representatives. It proves correct composition
and detector output for all finite strings by induction. [The exporter](export.py)
and the Python search are outside Lean. The check script regenerates the
file and rejects drift. The universal guarantee assumes the specified
wiring. Finite observations alone cannot establish it.

## How many experiments identify an unknown fragment?

Now suppose a fixed unknown fragment can be replayed between any prefix
and suffix with a fresh reset. Identify its effect among the ten. This is
a separate task from discovering the table.

| Protocol | Exact worst-case cost | Why fewer fail |
|---|---:|---|
| Commit to all probes in advance | 6 | Each column has two flashes. Ten distinct rows need at least 18 − q flashes for q columns. Thus 2q ≥ 18 − q. |
| Choose probes after each answer | 5 | Along the all-dark path each query excludes at most two effects. At most one more can be named at the leaf. |

For the first bound there can be at most one all-dark row and at most q
rows with one flash. All others cost at least two. The search examines
25 distinct probe columns, exhausts all smaller fixed panels, then finds
a six-probe panel. A separate minimax search constructs the decision tree.
[Budget.lean](Budget.lean) and [Adaptive.lean](Adaptive.lean) prove the
lower bounds. The exported panel and tree attain them.

## Attempts to break it

- Depth one returns a consistent two-class rule that fails on ABA.
  Depth two lacks closure. Depth three succeeds on this switch.
- A rival reverses the detector after ten actions. It gives the identical
  discovery transcript and fails agreement on every length-eleven string.
- Renaming the keys and reversing enumeration recovers the predictions.
  Replacing the wiring by two rotations yields five commuting classes.
  A permanently dark sensor yields one. Other rings of sizes 3, 4 and 6
  yield 6, 8 and 12 classes in the bounded Python check.
- [Tests](../../tests/test_mathematical_necessity.py) reconstruct permutations
  independently, check all triples, attack all five-column panels, replay
  the tree and compute subsequence counts independently through order seven.
  These are checks by the same author, with no external replication.

## Reproduce

From the repository root, with Python 3.12 and Lean 4.19.0 Std, run

```sh
python -m calibration.mathematical_necessity.experiment
python -m pytest -q tests/test_mathematical_necessity.py
sh calibration/mathematical_necessity/verify.sh
```

No training, self-modification, remote service, or dependency on an unmerged
branch is involved.
