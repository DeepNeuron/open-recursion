# When does a policy tell the whole story?

This supplementary analysis follows the [registered census](README.md). The exact criterion was developed after the census. It is a proof about the same two-event model with any finite history length. It does not assert a new classification in the literature on binary Parikh matrices. See [Salomaa and Yu (2010)](https://doi.org/10.1142/S0129054110007155) for earlier work on binary ambiguity.

Let a and b be the two local thresholds. Let z be the transfer threshold, starting from zero and measured exactly. For any feasible present state, [ambiguous_iff](Sequence.lean) proves

```math
\text{a different history has the same policy}
\quad\Longleftrightarrow\quad
\min(a,b,z,ab-z)\ge 2.
```

The four quantities count A events, B events, A-before-B pairs and B-before-A pairs. Pairs may be separated by other events. So the complete history is recoverable precisely when at least one of those counts is zero or one. The theorem assumes that all three thresholds can be recovered by observing choices at arbitrary costs. A single action is weaker evidence.

For example, with three of each type, transfer eight fixes the sequence AABABB. Transfer seven allows both AABBAB and ABAABB. At cost five the two latter histories still agree that the first A was necessary for paying.

## Why the boundary is sharp

Suppose two different words agree on all three thresholds. Peel off a common first letter if there is one. Equality persists on the tails because the other counts fix the contribution of the removed letter. At the first disagreement, a word starting with A has area at least b. One starting with B has area at most a(b−1). These bounds force at least two events of each type and two pairs in each direction. Reattaching a common prefix cannot lower any of these four counts.

Conversely, suppose all four counts are at least two. If b ≤ z ≤ a(b−1), both possible first letters leave a feasible rectangle. The area realization lemma constructs both tails. If z < b, remove a leading B. If z > a(b−1), remove a leading A and subtract b from the area. In either forced case the smaller problem still has all four counts at least two. Induction supplies two distinct completions.

## Replay

Run `bash research/affinity005/check-sequence.sh` separately from the registered replay. It checks the core and supplemental Lean reports in a temporary directory, then compares the criterion to recursive multiplicity on 36,456 exact observations through length 30. That finite check is supplemental and shares authorship with the solver. The Lean theorem does not depend on it.
