"""Verify sweep extrema by exact decision counts on each isomorphism class."""
from fractions import Fraction
from itertools import combinations, permutations
import json
from pathlib import Path
from census import backward, STARTS, SITES, summarize


def verify():
    pairs = list(combinations(SITES, 2))
    weights = {e: 1 << k for k, e in enumerate(pairs)}
    covered = set()
    reports = {"all": [], "connected": []}
    for mask in range(2**15):
        if mask in covered:
            continue
        edges = [(i, j) for (i, j), w in weights.items() if mask & w]
        graph = [set() for _ in SITES]
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
        if not all(graph):
            continue
        orbit = {sum(weights[tuple(sorted((p[i], p[j])))] for i, j in edges)
                 for p in permutations(SITES)}
        assert covered.isdisjoint(orbit)
        covered.update(orbit)
        hist = [sum(column) for column in zip(*(backward(graph, start, "P")
                                               for start in STARTS), strict=True)]
        value = Fraction(summarize(hist)["share"])
        reports["all"].extend([value]*len(orbit))
        todo, seen = [0], set()
        while todo:
            i = todo.pop()
            seen.add(i)
            todo.extend(graph[i] - seen)
        if len(seen) == 6:
            reports["connected"].extend([value]*len(orbit))
    saved = json.loads(Path(__file__).with_name("geometry.json").read_text())
    for label, scores in reports.items():
        row = saved[label]
        assert len(scores) == row["graphs"]
        for key, f in (("min", min), ("max", max)):
            assert str(f(scores)) == row[key]["share"]
            assert scores.count(f(scores)) == row[key]["witnesses"]
        print(label, len(scores), min(scores), max(scores))


if __name__ == "__main__":
    verify()
