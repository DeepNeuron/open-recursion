"""Reference search over *all* connected graphs, including those with cycles."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path

from . import reader

FROZEN = "dfb67a6b34f8698aa7c831d727e48fabce8b5a5fa5f1334f44c949f1a83039b4"
PAIRS = tuple(combinations(range(5), 2))
QUERIES = tuple((i, j, k) for i, k in PAIRS for j in range(5) if j != i and j != k)


def reachable(edges, omit=None):
    # Transitive closure after removing all edges incident to omit.
    rows = [1 << i for i in range(5)]
    for a, b in edges:
        if omit not in (a, b):
            rows[a] |= 1 << b
            rows[b] |= 1 << a
    for k in range(5):
        for i in range(5):
            if rows[i] >> k & 1:
                rows[i] |= rows[k]
    return rows


def graphs():
    for mask in range(1024):
        edges = tuple(e for i, e in enumerate(PAIRS) if mask >> i & 1)
        if reachable(edges)[0] != 31:
            continue
        cuts = [reachable(edges, j) for j in range(5)]
        bypass = sum(1 << q for q, (x, y, z) in enumerate(QUERIES)
                     if cuts[y][x] >> z & 1)
        yield frozenset(edges), bypass


def reference(words, family):
    changes = {e: sum(a != b for a, b in zip(format(words[e[0]], "05b"),
                                             format(words[e[1]], "05b")))
               for e in PAIRS}
    buckets = {}
    for graph, bypass in family:
        value = sum(map(changes.get, graph))
        group, bits = buckets.setdefault(value, ([], 0))
        group.append(graph)
        buckets[value] = group, bits | bypass
    best = min(buckets)
    winners = frozenset(buckets[best][0])
    gaps = {}
    for value in sorted(buckets):
        for i, triple in enumerate(QUERIES):
            if (buckets[value][1] >> i) & 1:
                gaps.setdefault(triple, value - best)
    # Every varying feature has separate optimum 1. Connect its two
    # classes internally and join them once. A static feature costs 0.
    universal = False
    if len(winners) == 1:
        graph = next(iter(winners))
        if is_line(graph):
            columns = zip(*(format(x, "05b") for x in words))
            universal = all(sum(col[i] != col[j] for i, j in graph) == len(set(col))-1
                            for col in columns)
    indirect = frozenset(e for e in PAIRS if all(e not in g for g in winners))
    return best, winners, indirect, gaps, universal


def is_line(graph):
    # Only called on minimum networks, hence trees.
    return len([x for x in range(5) if sum(x in e for e in graph) == 1]) == 2


def representatives():
    # Odd size prevents invariance under nonzero XOR (a fixed-point-free
    # involution). Every orbit has 32 members, exactly five containing zero.
    for other in combinations(range(1, 32), 4):
        words = (0, *other)
        if all(words <= tuple(sorted(x ^ shift for x in words)) for shift in other):
            yield words


def replay():
    if sha256(Path(reader.__file__).read_bytes()).hexdigest() != FROZEN:
        raise ValueError("reader differs from freeze")
    family = list(graphs())
    counts, costs, numbers, excess = (Counter() for _ in range(4))
    examples = {}
    for words in representatives():
        ans = reader.infer(frozenset(words))
        if ans != reference(words, family):
            raise AssertionError(words)
        n = len(ans.optima)
        if not all(len(g) == 4 for g in ans.optima):
            raise AssertionError("cycle survived")
        lines = sum(is_line(g) for g in ans.optima)
        shape = "only_lines" if lines == n else "only_branches" if not lines else "mixed"
        counts["catalogues"] += 32
        counts[shape] += 32
        counts["unique_line"] += 32 * (n == lines == 1)
        counts["unique_branch"] += 32 * (n == 1 and not lines)
        counts["universal_line"] += 32 * ans.universal_line
        numbers[n] += 32
        costs[ans.cost] += 32
        for gap in ans.excess.values():
            excess[gap] += 32
        for i, k in ans.indirect:
            middles = [j for j in range(5) if ans.excess.get((i, j, k), 0)]
            counts["indirect_pairs"] += 32
            counts["common_middle" if middles else "no_common_middle"] += 32
            if not middles:
                examples.setdefault("unspecified", [words, [i, k]])
        if ans.universal_line:
            examples.setdefault("universal_line", words)
        if n == lines == 1 and not ans.universal_line:
            examples.setdefault("weight_sensitive", words)
        for triple, gap in ans.excess.items():
            if gap >= 2:
                examples.setdefault("robust", [words, triple])
    count = counts["catalogues"]
    if (len(family) != 728 or count != comb(32, 5) or sum(excess.values()) != 30 * count
            or not all(counts[k] for k in ("unique_line", "only_branches", "no_common_middle"))
            or not excess[1]):
        raise AssertionError((len(family), counts, excess))
    counts.update(pairs=10*count, triples=30*count, at_minimum=30*count-excess[0],
                  plus_one=30*count-excess[0]-excess[1], unlimited=0)
    return dict(connected_graphs=len(family), representatives=count//32, totals=counts,
                minimum_cost=costs, optima_per_catalogue=numbers, bypass_excess=excess,
                examples=examples)


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
