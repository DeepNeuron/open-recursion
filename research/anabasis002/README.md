# ANABASIS-002 · Which claims survive a round trip?

Two learners can agree today and after every single new observation, yet
disagree after two. Whether a claim travels depends on what we translate
along with it.

[Hypothesis](../../hypotheses/H-9318.yaml) · [Preregistration](../../prereg/PRE-9318.yaml) ·
[Report](../../results/RES-9318.yaml) · [Proofs](Transport.lean) ·
[Finite census](report.json)

## The first separating experiment

A state records which of four evidence slots are enabled. The readout
asks whether **all three of A, B and C** are enabled. Two routes place
one piece of evidence at A and B respectively. Enabling an already
enabled slot has no effect.

| Common input sequence | First state | Second state | Readouts |
|---|---|---|---|
| Empty | A | B | false, false |
| A | A | AB | false, false |
| B | AB | B | false, false |
| C | AC | BC | false, false |
| D | AD | BD | false, false |
| A then C | AC | ABC | **false, true** |

Now replay with a dictionary that swaps A and B. Give the first learner
A then C and the second B then C. Both readouts stay false. The difference
comes from the intervention convention. This complements
[ANABASIS-001](https://github.com/DeepNeuron/open-recursion/pull/402),
where a fixed common alphabet and add-one forecasting rule made exact
paired responses sufficient.

## Where the routes come from

[Panel.lean](Panel.lean) supplies three proofs of the same proposition
using four assumptions of type p. The pinned
[LeanDuet extractor](https://github.com/DeepNeuron/leanduet/tree/57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c)
checked all three pairwise statement comparisons. Its elaborated proof
ports give these premise orders in the four arguments to `pack`.

| Proof | First | Second | Third | Fourth |
|---|---|---|---|---|
| home | A | B | C | D |
| turn | B | C | A | D |
| mirror | B | A | C | D |

We model two kinds of correspondence between distinct proofs.

* **Slot** follows the same premise in the common telescope.
* **Position** follows the premise occupying the same result position.

Travel from home to mirror by position and back by slot. A returns as B.
The analogous trip through turn cycles A, B, C. These loops generate
all six permutations of A, B, C and fix D. This action of closed paths
is the holonomy here. Using either convention consistently gives only
the identity loop. Mixing conventions is a modeling choice. LeanDuet
provides incidence data and does not certify the choice.

The initial theorem statements remain equal throughout. A slot being
enabled is a fact about access to a particular premise. Since every
premise here proves p, another derivation could reuse one available
premise. No withdrawal in this model disproves p. The simulated learners
update evidence sets. They do not train networks or edit proofs.

## The exact criterion

For invertible routes f and g from X to Y, a source claim P has a
single meaning at the destination precisely when it is unchanged by
each relative loop. In symbols,

$$
P(f^{-1} y)=P(g^{-1} y)\ \text{for all }y
\quad\Longleftrightarrow\quad
P(x)=P(g^{-1} f x)\ \text{for all }x.
$$

See `paths_iff_loops` in [Transport.lean](Transport.lean). A common
destination and invertibility matter. The result cannot be applied
unchanged to a lossy translator.

For each loop g and starting state x, pair x with g(x). Run a common
sequence of updates on both, or rename each update on the right by g.
The same g is used through the entire sequence. Join endpoints that must
agree, then take equivalence closure. A Boolean predicate travels exactly
when it is constant on every resulting block. With b blocks this leaves
2^b predicates, including true and false. The census tests all **65,536**
Boolean functions on the 16 states. These are distinct truth tables,
not counts of Lean theorems or of naturally occurring claims.

| Regime | Complete information a traveling claim may use | Blocks | Predicates |
|---|---|---:|---:|
| Today | Number enabled among ABC, and D | 8 | 256 |
| At most one common addition from every state | Any of ABC, and D | 4 | 16 |
| Any sequence of common additions | Any of ABC, and D | 4 | 16 |
| Common additions and withdrawals | D alone | 2 | 4 |
| Translated additions and withdrawals | Number enabled among ABC, and D | 8 | 256 |

For example, adding A to A and B ties the one- and two-slot cases.
Adding B to AB and AC ties the two- and three-slot cases. Thus all
nonempty ABC cases collapse. Deleting B from A and B also ties the
singleton to the empty case. D stays fixed by every loop. The four
remaining predicates are true, false, D and its negation.

This explains the apparent tension with the first example. One-step
agreement at **one starting pair** can fail at depth two. One-step
agreement at **every state and loop** suffices for all future additions
in this panel. For example, AC versus BC already separates under A.
This is a claim about constancy of the readout across paths after each
sequence. Its value can still change over time.

## Salvaging part of a claim

If A is enabled, the strongest consequence invariant under today's
routes is *some member of ABC is enabled*. Every invariant consequence
must also follow from B and from C, by symmetry. Lean proves this in
`strongest_consequence`. The weakened claim survives common additions
but can fail under withdrawal.

In the other direction, the largest invariant subset of a proposed
truth set consists of whole blocks lying inside it (`maximal_core`).
For “A is enabled” today, that subset is “all of ABC are enabled”.
This sufficient condition and the weaker necessary consequence answer
different questions.

As in LeanDuet partial certainty, reason inside each correspondence
before intersection. For a single active A, **every** route supports
the disjunction A or B or C, and **no** route supports A and B. Pooling
premises across routes fabricates that conjunction. As an additional
regression control, a fourth order that can swap C and D removes the
anchor. Under common writes only the two constants survive.

## Reproduction and scope

Use Python 3.12, Lean 4.19.0 with Std, and pytest for the tests. From
the repository root run

```sh
bash research/anabasis002/check.sh
python -m pytest tests/test_anabasis002.py -q
```

For a fresh native projection, also install Lake and pass the absolute
path of a clean, trusted LeanDuet checkout at the revision above to
`check.sh`. This executes the checkout's Python and Lean code. The
default replay uses [projection.json](projection.json), which pins the
fixture digest. Neither path downloads dependencies.

[transport.py](transport.py) closes the path graph and searches reachable
state pairs. [audit.py](audit.py) independently computes invariance under
two generators and repeatedly removes predicates whose pullbacks under
an allowed write leave the surviving family. It compares full sets of
truth tables. Translated writes are checked by commutation. These are
same-author tests, with shared assumptions.

Lean checks the general route and core results, the concrete invariant
languages for arbitrary finite histories, and the separating example.
The link from the projected syntax to the six modeled permutations,
the numerical counts and the implementations are checked outside Lean.
No claim of independent reproduction, spontaneous convergence or transfer
between trained agents follows from this constructed example.
