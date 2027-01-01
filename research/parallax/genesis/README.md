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

# PARALLAX — The Geometry of Epistemic Genesis

**Can a learner invent a distinction that refutes its own one-category model?**

Imagine six rooms that look exactly alike. The learner knows how to perform
and undo moves. After each trial it gets one bit, whether it returned to
the room where the trial began. It receives no room names, addresses,
map, room count or examples of a desired distinction.

The learner finds a question it can ask of **any** room.

> If I do a, then b, then b again, will I be back here?

In the first world this question splits the rooms into two classes.
Every test of at most two moves is constant across the rooms. In a second
world every short answer is identical to the first world's, yet **no**
sequence of any length distinguishes rooms there.

| Test | First world, start | First world, after a | Ring, anywhere |
|---|---|---|---|
| a | No | No | No |
| b | No | No | No |
| aa | Yes | Yes | Yes |
| ab | No | No | No |
| abb | No | Yes | No |

One can name six destinations in either world. Only the first world
admits different **kinds** of location under the experiments allowed here.
The feature is a reusable procedure. A lookup of the path taken from
a privileged home address would solve a different problem.

## What the learner starts with

[Exteriority](https://github.com/DeepNeuron/open-recursion/pull/503)
assumed a recorder that could already address probes the predictor merged.
Here the learner creates addresses from the actions it can repeat.
[The Minimum Sufficient Past](../past/) starts with a transition table.
[The Endogenous Birth of a Concept](../emergence/) learns predictive
classes from a bounded family of hidden machines. Here no state bound
or hypothesis list is supplied. The target is an intrinsic distinction
between locations under a fixed vocabulary of reversible experiments.

Actions are deterministic, total and named. Every action has a known
undo. A trial starts at the same origin and reports exact equality with
that origin at its end. A failed return still requires reset or undoing
the **entire** trial before the next one. The learner can store action
strings, compose them, and compare answers. Reversibility of the modeled
state says nothing about costs or harms outside that state.

This supplies a relational primitive. If all the learner has is a constant
sensor, Boolean operations and moves, every program remains constant
(`blind_flat`). If a fingerprint, clock or room ID leaks into the equality
bit, the model no longer describes the instrument. The result concerns
invention of a predicate within a supplied experimental language. It leaves
the origin and reliability of the comparator open.

## How one bit builds the map

Write `back(u)` for the inverses of the moves of u in reverse order. Read
concatenation left to right.

1. Two paths u and v reach the same location precisely when
   `u back(v)` returns to the origin.
2. A word w closes at the destination of u precisely when
   `u w back(u)` returns to the origin. The same w can therefore be
   compared across locations without a local sensor.
3. Starting with the empty word, extend each known path by each button.
   Compare that destination with the earlier paths. Record the matching
   destination or give the new one its first path as a name.

On a finite reachable component this process eventually runs out of new
paths to extend. The certificate checks the root, every pair of distinct
names and each outgoing edge. Induction then covers **every** finite walk.
This justifies stopping without a prior room count. An exhausted query
budget is inconclusive. Disconnected components stay outside the claim.

[discover.py](discover.py) uses that map to search pairs of locations
breadth first. Move both by the same word until precisely one is back
at its own start. A repeated pair has the same possible continuations.
It suffices to compare the origin with each other location since every
nonconstant bit differs from its value at the origin somewhere.
The returned word minimizes the length of the location test. This does
not minimize mapping, transport, restoration or query cost.

## Exact obstruction and two ways to search

[Genesis.lean](Genesis.lean) proves the following equivalence on a connected
system, finite or infinite. For two locations x and y these statements agree.

- Every return word gives the same answer at x and y.
- Every program built from constants, Boolean operations, moving before
  a subtest, and return tests gives the same answer there.
- There is a bijection taking x to y that commutes with each named move.

For the hard direction, map the endpoint of each path from x to the
endpoint of the same path from y. Path comparison makes that assignment
well defined and injective. Reversibility makes y a valid origin too,
giving surjectivity. Thus a feature exists exactly where this symmetry
fails. Any representation that answers all loop questions has to preserve
the split. This uses elementary facts about reversible actions and their
symmetries. We claim no new principle of group theory.

The Lean function `search` also works without building a map. At depth n
it enumerates test and access words of length at most n and checks the
two origin readings. `search_sound` certifies a reported split.
`search_complete` proves eventual discovery if a split exists, given a
complete finite alphabet. A single depth with no hit proves no global
negative. The separate certificate theorems justify the finite map route.
Lean checks the model, certificate implications and direct search. The
optimized Python implementation is tested separately.

## Attempts to break the inference

- **A control with the same short answers.** In the ring, a moves three
  steps and b moves one step modulo six. Every word is a translation.
  In the first world a swaps (0,1), (2,3), (4,5) and b cycles
  (0,2,1,4,3,5). In both worlds B undoes b, and a undoes itself.
  Lean checks all words through length two, proves uniformity on the
  ring forever and computes the witness `abb` with access path `a`.
  Each Python demonstration uses 48 distinct reset queries to build its
  map. The first test returns true at rooms 1 and 5 only.
- **Remove undo.** One button increments a counter that saturates at
  one or at two. Starting at zero both systems report a return only for
  the empty word. After one step another press fixes the first counter
  and changes the second. Even the full origin language loses that fact.
- **Let the comparator see only part of the state.** Run the ring and
  the first world in lockstep, starting at (0, 0). Compare only the ring
  coordinate. Lean proves that *every possible query* agrees with the
  ordinary ring, including trials starting elsewhere. Yet on the full
  state, `abbb` fails to return at (0, 0) and returns after moving once
  by b. Even an internally consistent, closed map cannot certify what its
  own equality sensor ignores.
- **Treat missing answers as negative.** A missing comparison cannot
  certify that two paths are distinct. The solver rejects non-Boolean
  readings. The tests also corrupt a map edge and cut the query budget
  just before closure.

## Finite cross-check

[challenge.py](challenge.py) sees the actual permutations and enumerates
their generated group in order of word length. It checks reconstructed
locations and edges, the shortest split for every location pair, transported
witnesses and the shortest nonconstant test. Sizes 1–5 cover every ordered
pair of permutations. At size 6 the slice uses every fixed-point-free
involution a and every fixed-point-free permutation b. The slice was selected
after exploring examples. Inverses are available throughout.

| Size | Disconnected, excluded | Uniform | First at 1 | First at 2 | First at 3 |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 1 | 0 | 0 | 0 |
| 2 | 1 | 3 | 0 | 0 | 0 |
| 3 | 10 | 8 | 18 | 0 | 0 |
| 4 | 150 | 42 | 336 | 48 | 0 |
| 5 | 3,336 | 144 | 9,120 | 1,800 | 0 |
| 6, restricted | 375 | 480 | 0 | 2,760 | 360 |

The comparison covers 15,120 connected labeled systems and 167,277
unordered pairs of different locations. It is a finite implementation
check, with no prevalence inference or claim about real agents.

From the repository root with Lean 4.19.0, Python 3.12 and pytest, run
`bash research/parallax/genesis/check.sh`. The script checks the proofs
with warnings as errors, prints axiom dependencies, runs both demonstrations,
compares the census to [census.txt](census.txt) and runs the focused tests.
All checks are author-run. Independent reproduction remains open.
