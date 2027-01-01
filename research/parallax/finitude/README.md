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

# PARALLAX — The Geometry of Epistemic Finitude

**Can a learner discover that its universe of possibilities is finite
without a trusted upper bound?** Yes, for the states reachable from a
fixed start under a known set of deterministic actions. The learner can
derive an upper bound by proving that every available move stays inside
a finite map. A long run without novelty alone supplies no such proof.

[Identity](https://github.com/DeepNeuron/open-recursion/pull/505)
started with a state ceiling and difference reports. Here we remove
the ceiling, allow branching actions and ask what evidence can replace
it. We prove that difference reports alone cannot do this when any
action is available. Some positive evidence of sameness must survive.

## Two worlds that look identical for five moves

On the integer line, start at zero and let a send x to −x and b send x
to 1−x. Each button undoes itself everywhere. Yet doing a then b adds
one, so alternating the buttons reaches infinitely many states. Now take
the same moves modulo six. The result is a ring of six states.

[The survey](survey.py) receives a comparison callback. At depth d it
compares the endpoints of every pair of distinct paths of length at most
d, including the empty path. The auditor sees only the answers and the
two button names. It gets neither the world type nor the size.

| Depth | Paths | Comparisons | All readings agree across worlds | Ring verdict | Line verdict |
|---:|---:|---:|---|---|---|
| 4 | 31 | 465 | Yes | Undetermined | Undetermined |
| 5 | 63 | 1,953 | Yes | Undetermined | Undetermined |
| 6 | 127 | 8,001 | No | Finite, at most 6 | Undetermined |

At depth five the line endpoints range from −2 to 3. Reduction modulo
six still preserves every equality. At depth six, −3 and 3 first collide
in the ring. Both worlds have already shown six states at depth five.
The decisive evidence is what happens when a move leaves the explored
part of the line. The line's infinity follows from its algebraic rule,
which the learner never receives.

## The exact criterion

Every path starts from the same root. Claims say that two named paths
end in the same state or in different states. Moves are total, deterministic
and stable across trials. There is no reversibility assumption. Strings
in Python are in execution order. In Lean, the most recent action is the
head of a list.

1. Collect the empty path, all recorded paths and every prefix.
2. Merge reported equalities. Whenever two merged paths have a recorded
   extension by the same action, merge those extensions too. Repeat until
   stable. A reported difference inside a merged class is a contradiction.
3. For each remaining class and each action, look for a recorded outgoing
   edge from **any** representative. Every edge must be accounted for.

[The Lean proof](Finitude.lean) gives both directions in `finitude_iff`.
A consistent record forces finiteness exactly when step 3 succeeds.

- **Closed.** Induct on arbitrary future paths. Every endpoint coincides
  with a recorded representative. The class count is an upper bound.
  It is attained by the world that keeps precisely the required equalities
  (`covered`, `exact_replay`).
- **Open.** At a missing edge, send the learner to one extra absorbing
  state or to the beginning of an infinite chain. Both worlds realize
  exactly the same equality relation on **all** recorded prefixes,
  including pairs nobody compared. Hence the verdict is undetermined.
- **Inconsistent.** No admissible world fits. The auditor refuses to
  deduce finiteness from a contradiction.

For example, write ε for the empty path. The claims a = ε and bb = ε
leave the move a after b open. Add ba = b and every move from the two
classes is covered. The upper bound is two. Adding an untested button c
immediately reopens the question.

## Fallible sources

No single equality claim has to be trusted in advance. Group reports by
their actual failure source. Enumerate removals of at most f whole groups,
discard inconsistent branches, and require at least one survivor. Finiteness
is forced exactly when every survivor closes (`alternatives_iff`). For
this finite family the largest surviving class count gives the tight
upper bound. A single consistent open branch defeats certification.

With one button, source A reports a return after two moves and source B
reports a return after three. At most one source is wrong. A two-cycle
refutes B and a three-cycle refutes A. Yet every admissible world has
**at most three reachable states** and must return at step six.
`TwoSources` proves these statements even without assuming an inverse.
The bound on faulty sources and the grouping are external assumptions.
Counting duplicated reports as separate sources can invalidate the inference.

## What can be discovered eventually?

With a complete finite action list and exact path comparisons, try
successive depths. If the reachable set is finite, pick a shortest path
to each state. One layer beyond the longest such path suffices to see
every transition. The learner need not know that depth beforehand.
`recognition_iff` proves eventual success exactly for finite reachable
systems. No single failed depth certifies infinity. `finite_rival` gives
a finite alternative at every finite depth, even for an infinite system.

This guarantee is conditional. Arbitrary missing or faulty reports can
prevent discovery forever. `differences_only` and `missing_button` prove
two such obstructions. A comparator that merges distinct physical states
may support only a finite observable model, as in
[Genesis](https://github.com/DeepNeuron/open-recursion/pull/504).
No experiment here establishes that the button list exhausts nature,
that hidden state was measured faithfully, or that unreachable states
are finite.

## Replay and independent calculation

From the repository root with Lean 4.19.0, Python 3.12 and pytest, run
`bash research/parallax/finitude/check.sh`. The script checks the Lean
file with warnings as errors, reports axiom dependencies, and runs the
examples, depth survey, finite cross-check and tests.

[The solver](infer.py) implements merging and source deletion. For small
inputs [a second calculation](challenge.py) enumerates all 877 partitions
of the seven paths through depth two on two buttons. Exactly 403 respect
deterministic transitions. It tracks each partition's source contradictions
directly. It checks every choice of up to three distinct unordered pairs
and every assignment of equal or different to those pairs, with three
fault and grouping configurations. The two methods agree in all 34,569
cases.

| Result | Cases |
|---|---:|
| Finite, tight upper bound 1 | 311 |
| Finite, tight upper bound 2 | 230 |
| Undetermined | 33,334 |
| Inconsistent | 694 |

[Tests](../../../tests/test_parallax_finitude.py) include repeated claims,
propagation across multiple steps, a non-invertible control and longer
paths. The grouping search is exponential and the complete survey grows
exponentially with depth. These are small synthetic checks. Both
implementations share an author. The Lean theorems concern the mathematical
model. The Python code has no formal refinement proof, and independent
reproduction remains open.
