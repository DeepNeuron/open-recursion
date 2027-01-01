# ANABASIS-023 · The Geometry of Becoming

Can an intelligence discover the necessity of succession from coexistence
and relational structure alone?

**A relation can force a middle. It cannot establish that anyone passed
through it.** [022](https://github.com/DeepNeuron/open-recursion/pull/490)
supplied a history to reconstruct. Here the reader receives five distinct
profiles as an unordered set. It has no time variable, transitions,
endpoints, copying rule or requirement to arrange the profiles in a line.

[Hypothesis](../../hypotheses/H-9339.yaml) · [Design](../../prereg/PRE-9339.yaml) ·
[Report](report.json) · [Result](../../results/RES-9339.yaml)

## The smallest example

Place three objects on a table with profiles 00, 01 and 11. Charge u for
a difference in the second feature and v for a difference in the first,
both positive. Ask for a connected network of minimum total difference.

| Link | Cost |
|---|---:|
| 00 to 01 | u |
| 01 to 11 | v |
| 00 to 11 | u + v |

Every cheapest network puts 01 between 00 and 11. The optimum costs
u + v. A route bypassing 01 still has to leave 01 connected to the rest
of the catalogue. The least additional cost is exactly **min(u, v)**.
This holds for arbitrary positive integer prices in
[Coexistence.lean](Coexistence.lean).

The three objects can remain on the table forever. They could also be
three observations from a run in either direction. Even a reader that
receives the graph and every relation computed from the set sees the
same evidence in those worlds. Lean formalizes this obstruction for any
observation function of the support and graph, provided the alternative
worlds are admitted. To infer actual passage one needs evidence or a
law connecting this structure to dynamics.

## A necessary middle without a necessary identity

Take 00000, 00001, 00010, 00011 and 00100. A minimum network costs four.
Consider the endpoints **00001** and **00010**. Joining them directly
costs two and would leave only two units for the three other links needed
to connect five profiles. A direct link is impossible at the minimum.

Two optimal networks instead route through different single intermediates.

| Middle | Remaining two links completing an optimal network |
|---|---|
| 00000 | 00001 to 00011 and 00000 to 00100 |
| 00011 | 00001 to 00000 and 00000 to 00100 |

Every optimal connection needs *some* intermediate. No individual
intermediate belongs to all routes. The [tests](../../tests/test_anabasis023.py)
check both witnesses, a forced star and a line that changes under reweighting.

## What makes a line necessary?

The supplied principle is minimum total feature difference subject to
connectivity. An edge costs the number of features that differ. Branches
and loops are allowed. This is one explicit criterion for relating the
objects. Its relevance to any physical system needs separate justification.

[Network.lean](Network.lean) proves an exchange argument directly for
connected networks. Suppose an edge costs C. If a third vertex can
connect to either endpoint for less than C − k each, that edge cannot
occur within k units of optimum. Removing it and adding one of those two links
preserves connectivity. The replacement saves more than k.

Consequently, if every link skipping a rank has such a witness, the
network can join only adjacent ranks. With distinct consecutive ranks,
connectivity forces every consecutive link. Every walk between opposite
sides must visit the intermediate rank, even if a walk repeats vertices.
The proposed rank is a certificate for the proof. The reader never
receives it.

For the feature-price test, each varying binary feature must change on
at least one edge of every connected network. If a line changes each
feature at most once, it attains all these lower bounds simultaneously.
Every skipped link costs the sum of the individual segments for any
strictly positive weights. The exchange argument therefore forces this
line. Conversely, if a feature changes twice or more, connect each of
its two classes internally and join them once. A sufficiently high price
on that feature makes this competitor cheaper. Thus a unique unit-cost
line need not survive a different choice of feature costs.

## Exhaustive replay

[Registration](https://github.com/DeepNeuron/open-recursion/commit/3075364f66d9585568c8714e884cce522b72b015)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/6c53e1d199f5e5bcb2647f8b1be464d3b88e70fb).
The panel covers all 201,376 five-element subsets of the 32 five-bit
profiles. Each catalogue counts once. The numbers describe this panel,
with no distributional claim about physical systems.

| Shape of all minimum networks | Catalogues |
|---|---:|
| Only lines | 62,304 |
| Only branching trees | 31,360 |
| Both lines and branches | 107,712 |

Of the first group, 45,280 have one unique line. Only 5,760 keep it
under every positive feature weighting. Among the second group, 20,000
have a unique branching tree. An undirected line always leaves both
orientations available.

Of 2,013,760 endpoint pairs, 933,440 have no direct edge in any optimum.
Of these, 758,240 have at least one common mandatory middle and 175,200
have none. For a specified middle, the unit of analysis changes to
6,041,280 triples with unordered endpoints.

| Cost allowed above minimum | Triples with a mandatory middle |
|---|---:|
| Zero | 1,045,600 |
| One | 29,760 |
| Two or more | 0 |

In the catalogue 00000, 00001, 00010, 00111, 11111, the minimum costs
six. Every network of cost at most seven requires 00111 on the route
between 00000 and 11111. At eight a bypass is possible.

## Reproduction

The [reader](reader.py) enumerates all 125 labelled trees by Prüfer code.
Positive edge costs exclude cycles at minimum. Even for the bypass query,
a simple path avoiding the middle extends to a spanning tree inside the
network, so dropping other edges cannot make the bypass more expensive.
The [reference](replay.py) checks all 728 connected simple graphs on five
vertices using transitive closure after vertex deletion. It checks the
full set of minimizers, indirect pairs, every bypass cost and robustness
to feature prices. Both methods have the same author.

Complementing any combination of features preserves differences. A
nonidentity complement pairs profiles without fixed points, so cannot
preserve a five-element set. Each orbit has 32 catalogues, five of them
containing zero. We use the lexicographically smallest of those five
and weight each of 6,293 representatives by 32. The report includes
cost, ambiguity and bypass histograms.

From the repository root with Python 3.12 and Lean 4.19.0, run

```sh
bash research/anabasis023/check.sh
python -m pytest tests/test_anabasis023.py -q
```

The script checks the frozen source digest, exact replay bytes and Lean
proofs. The finite census and the five-bit weighting checks are Python
results. Independent reproduction remains open. No code dependency on 022.
