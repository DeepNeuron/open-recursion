---
class: descriptive
status: worked-example
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  date: "2026-12-17"
  limitation_origin: unknown
  notes: >-
    Prepared for ericwithac after reading the retrospective and the published
    witness. Independence class unknown. This calculation checks one graph.
---

# Checking the 13-vertex counterexample to Conjecture 402

The [WOWII retrospective](retrospective-wowii-lean4-palomar-batch.md)
reports a graph, `G13`, for which the [proposed bound](https://github.com/google-deepmind/formal-conjectures/blob/9c07ad104a66d835e6318480010d5c17f940adec/FormalConjectures/WrittenOnTheWallII/GraphConjecture402.lean)
would require **5 ≤ 4**. You can check both sides by hand or enumerate all 8,192
vertex subsets with Python. This checks the arithmetic of the published
example. It leaves the original search, Lean proof and registry review
outside its scope.

## Draw the graph

Use the labels from [the published adjacency rule](https://github.com/rbethencourt/wowii-402-disproof/blob/f018128da16287e6dbf49d6f5508e84f2a721af2/WOWII402/Proof.lean#L28-L44).
Make a clique on vertices 5 through 12. Add edges 1–2 and 3–4. Join
vertex 0 to vertices 1 through 7. There are no other edges. Every vertex
can reach 0 in at most two steps.

| Vertices | Degree | Neighbors of maximum degree |
| --- | ---: | ---: |
| 0 | 7 | 3 |
| 1 through 4 | 2 | 0 |
| 5 through 7 | 8 | 2 |
| 8 through 12 | 7 | 3 |

The conjecture bounds the **2-domination number** by twice the sum of
three quantities. The first counts isolates among the minimum-degree
vertices. It is zero because the two edges 1–2 and 3–4 survive when
all other vertices are removed. The second counts vertices with exactly
one maximum-degree neighbor. The last column shows why this is zero too.

The third is the **total domination number**. Every vertex, including
each chosen vertex, needs a neighbor in the chosen set. One vertex
cannot be its own neighbor. The pair `{0, 5}` works, so the bound is
`2 × (0 + 0 + 2) = 4`.

There are three such pairs. Without 0, covering both ends of each
small edge would require all four endpoints. With 0, the other vertex
must be adjacent to 0 and to vertices 8 through 12. Only 5, 6 and
7 do both.

## Why five vertices are necessary and sufficient

For 2-domination, only vertices **outside** the chosen set need two
chosen neighbors. At least two clique vertices must be chosen. Otherwise
some vertex among 8 through 12 would be outside the set with at most
one chosen neighbor, since all its neighbors are in the clique.

- With 0 chosen, each of 1–2 and 3–4 needs at least one chosen endpoint.
  That gives at least `1 + 2 + 2 = 5` vertices.
- Without 0, all four endpoints must be chosen. An omitted endpoint
  could count only its partner. That gives at least `4 + 2 = 6`.

The set `{0, 1, 3, 5, 6}` works. In fact either endpoint of each edge
and any two clique vertices work alongside 0. There are 28 ways to
choose two of eight clique vertices, giving `2 × 2 × 28 = 112` minimum sets.

## Run the check

From the repository root, run `python -m doctest -v docs/wowii-402-witness.md`.
The examples use only the standard library. The first two output pairs give
the minimum size and number of sets attaining it for total domination and
2-domination, respectively. The remaining values give the two auxiliary
counts and the resulting bound.

```pycon
>>> from collections import Counter
>>> from itertools import combinations
>>> edges = set(combinations(range(5, 13), 2)) | {(1, 2), (3, 4)}
>>> edges.update((0, v) for v in range(1, 8))
>>> len(edges)
37
>>> def check(edges):
...     neighbors = {v: set() for v in range(13)}
...     for u, v in edges:
...         neighbors[u].add(v)
...         neighbors[v].add(u)
...     degree = {v: len(adj) for v, adj in neighbors.items()}
...     minimum, maximum = min(degree.values()), max(degree.values())
...     low = {v for v in degree if degree[v] == minimum}
...     high = {v for v in degree if degree[v] == maximum}
...     isolates = sum(neighbors[v].isdisjoint(low) for v in low)
...     one = sum(len(adj & high) == 1 for adj in neighbors.values())
...     total, two = Counter(), Counter()
...     for size in range(len(neighbors) + 1):
...         for subset in combinations(neighbors, size):
...             chosen = set(subset)
...             if all(adj & chosen for adj in neighbors.values()):
...                 total[size] += 1
...             if all(len(neighbors[v] & chosen) >= 2 for v in neighbors.keys() - chosen):
...                 two[size] += 1
...     t, k = min(total), min(two)
...     return (t, total[t]), (k, two[k]), isolates, one, 2 * (isolates + one + t)
>>> check(edges)
((2, 3), (5, 112), 0, 0, 4)

```

As a control, remove just the edge 0–7. Only 5 and 6 now have maximum
degree. Each sees exactly one maximum-degree neighbor, the other one.
The two minima stay the same, but the bound rises to 8 and holds.

```pycon
>>> check(edges - {(0, 7)})
((2, 2), (5, 112), 0, 2, 8)

```
