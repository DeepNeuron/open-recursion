---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2027-01-01"
  limitation_origin: unknown
---

# PARALLAX — The Geometry of Epistemic Identity

**Can a learner establish sameness when nobody it trusts can tell it
that two states are the same?** Yes, for a bounded deterministic process.
Knowing only that the process is finite leaves every proposed equality
between different times open to challenge, even with infinitely many
truthful reports of difference.

[Genesis](https://github.com/DeepNeuron/open-recursion/pull/504) gave the
learner an exact return bit. Here the learner has no return bit, inverse
move, reset or state labels. It sees a clock and reports of **difference**
along one trajectory. The model assumes a fixed deterministic update,
accurate time indices, a ceiling on the number of visited states, and a
bound on how many sources can be wrong. No particular source is privileged.
Missing reports carry no information. A verdict concerns equality of state
under that model. It cannot settle personal identity or subjective experience.

## Four claims of difference imply a return

At most six states are visited. Each of four distinct sources supplies one
comparison. Any one source may be wrong. Did time 6 return to time 0?

| Source | Report | Gap | Cycle lengths contradicted |
|---|---|---:|---|
| A | Time 5 differs from time 8 | 3 | 1, 3 |
| B | Time 5 differs from time 9 | 4 | 1, 2, 4 |
| C | Time 5 differs from time 20 | 15 | 1, 3, 5 |
| D | Time 5 differs from time 25 | 20 | 1, 2, 4, 5 |

By time 5 the process must be on its eventual cycle. Each cycle length
from one through five contradicts at least two sources. Six fits every
report. A six-cycle consumes the entire allowance, leaving no room for
a transient before it. **Times 0 and 6 must coincide.** No report even
mentions either time.

[Identity.lean](Identity.lean) proves the entire equality pattern is forced.
Several small changes break the conclusion.

- Allow seven states. A seven-cycle also fits and separates times 0 and 6.
- Treat B and D as reports from one source. A four-cycle now fits within
  the fault budget. Repeating either report adds no new source.
- Move every comparison to start at time 0, keeping the gaps. An initial
  state followed by an absorbing state satisfies all four inequalities.
- Add a fifth source claiming times 0 and 6 differ. With one fault allowed
  the six-cycle still wins and the fifth source must be wrong on that claim.
  With zero faults the evidence is inconsistent. No conclusion is licensed.

## Sharp cost of this return certificate

For a true six-cycle, a clean panel that forces the return at time 6
despite a budget of f faulty sources needs at least **2(f + 1)** sources
when each supplies a single comparison. That many suffice.

Consider two rivals. Each spends one time step in a transient, then cycles
with period two or three respectively. Both deny the return at time 6.
If a comparison contradicts both rivals, its endpoints agree on the true
six-cycle too. Thus each truthful report rules out at most one rival, and
each rival must contradict at least f + 1 sources. For the matching design
use f + 1 distinct sources per comparison at gaps 20 and 15 starting at
time 5. The four different gaps above are another optimum for f = 1.

This counts received, truthful, one-comparison certificates assessed under
a fault budget. It does **not** guarantee that the same number of solicited
reports will suffice after adversarial deletions or replacements. Grouping
by real failure source is an external assumption. Statistical independence
is unnecessary. Issuing additional names cannot justify the bound.

## What the learner can recover in general

Index time from zero. Let n be the first time any state repeats and a the
earlier time it repeats. Then 0 through n−1 visit distinct states and the
transition after n−1 goes back to a. There are N(N+1)/2 possible pairs
with 0 ≤ a < n ≤ N. The learner receives neither a nor n.

1. **One collision controls all future equalities.** Every equality of
   trajectory X also holds in Y exactly when Y agrees on X's first
   collision. Simultaneously rewind both trajectories by the same cycle
   length to reduce any proposed equality to indices before n. This proves
   `refinement_iff` without assuming a particular state encoding.
2. **A sharp observation horizon.** Suppose every true difference among
   times 0 through N happens to be reported. The learner has no guarantee
   of completeness, so silence still leaves room for extra differences.
   A competitor that merges any actually distinct pair must already
   violate a report at its own first collision, by time N. No later true
   difference can remove another survivor. For N ≥ 2, two different
   N-state trajectories can agree on every comparison through time N−1.
3. **Exact recovery requires saturation.** In this best case of truthful
   differences and no fault allowance, the entire equality relation is
   forced exactly when n = N. A competitor must repeat by N and cannot
   repeat before N. Only one earlier index can fit.
4. **Slack hides a new state.** If n < N, prepend a fresh state and play
   the original trajectory one step later. Every equality in this delayed
   trajectory implies an original equality by determinism. Every original
   difference is preserved, while the original first collision disappears.
   Without a known ceiling, repeat this construction until any proposed
   pair of distinct times has been separated. Each rival remains finite.

For sparse or fallible evidence, charge a candidate one fault per source
with at least one contradicted report. Keep all candidates within budget.
`finite_search` justifies the canonical representatives. `frontier` shows
that checking the N candidates of size exactly N suffices to test a universal
**equality** claim. Delaying a smaller counterexample preserves the difference
and never increases its fault cost. This shortcut fails for **difference**
claims. With N = 2 and no reports, both size-two candidates split times
0 and 1, but a one-state trajectory is also allowed. The executable keeps
all sizes and distinguishes agreement, disagreement, ambiguity and an
empty candidate set.

## Replay and scope

Run from the repository root with Python 3.12, pytest and Lean 4.19.0.

```sh
bash research/parallax/identity/check.sh
```

- [Lean](Identity.lean) checks the abstract claims, the concrete panel and
  the matching bounds. The script treats warnings as errors and prints
  axiom dependencies.
- [The solver](infer.py) uses canonical tails and cycles. It takes a mapping
  from source name to tuples of time pairs. Each pair asserts a difference.
- [The cross-check](challenge.py) follows every labeled transition table
  on one to four states from state zero. It compares the solver with direct
  simulation on every subset of pairs through time N, using individual
  sources or grouping by earlier time, with fault budgets zero and one.
  The 4,392 input configurations give 153,176 pair verdicts through time 2N.
  Separately, 120 of the 46,656 labeled six-state functions fit the sparse
  example. All 120 are six-cycles. The counts describe the constructed
  inputs only.
- [Tests](../../../tests/test_parallax_identity.py) include incomplete
  panels, repeated reports, an actual false report, the bound change,
  transients, inconsistent data and malformed inputs.

These are author-run mathematical and implementation checks. The Python
solver has no formal refinement proof. The evidence supplies no independent
validation of its own state ceiling, source grouping or clock.
