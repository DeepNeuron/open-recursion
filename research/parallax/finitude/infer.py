"""Exact reachable-finitude audit for small, source-grouped path records.

Strings use execution order, so 'ab' does a, then b. The empty path is ''.
All inputs are synthetic. The enumerator is exponential in the source budget.
"""

from dataclasses import dataclass
from itertools import combinations
from typing import Literal


@dataclass(frozen=True)
class Claim:
    left: str
    right: str
    same: bool


@dataclass(frozen=True)
class Graph:
    classes: tuple[tuple[str, ...], ...]
    # Rows are in class order, columns in alphabet order. None is an open edge.
    edges: tuple[tuple[int | None, ...], ...]

    def gap(self) -> tuple[int, int] | None:
        return next(((i, j) for i, row in enumerate(self.edges)
                     for j, dest in enumerate(row) if dest is None), None)


@dataclass(frozen=True)
class Result:
    verdict: Literal["finite", "undetermined", "inconsistent"]
    upper: int | None
    # A branch attaining the bound, or a counterexample to closure.
    removed: tuple[str, ...] = ()
    graph: Graph | None = None


def _branch(alphabet: str, claims: list[Claim]) -> Graph | None:
    paths = {""}
    for c in claims:
        for word in (c.left, c.right):
            paths.update(word[:i] for i in range(1, len(word) + 1))
    words = sorted(paths, key=lambda w: (len(w), w))
    parent = {w: w for w in words}

    def find(w):
        while w != parent[w]:
            parent[w] = parent[parent[w]]
            w = parent[w]
        return w

    def merge(u, v):
        x, y = find(u), find(v)
        if x == y:
            return False
        parent[y] = x
        return True

    for c in claims:
        if c.same:
            merge(c.left, c.right)
    # Rebuild the transition index after every pass that merged classes.
    while True:
        seen = {}
        changed = False
        for w in words[1:]:
            key = (find(w[:-1]), w[-1])
            other = seen.setdefault(key, w)
            if merge(other, w):
                changed = True
        if not changed:
            break

    if any(not c.same and find(c.left) == find(c.right) for c in claims):
        return None
    groups = {}
    for w in words:
        groups.setdefault(find(w), []).append(w)
    index = {key: i for i, key in enumerate(groups)}
    edges = tuple(tuple(index[find(seen[key, a])] if (key, a) in seen else None
                        for a in alphabet) for key in groups)
    return Graph(tuple(tuple(g) for g in groups.values()), edges)


def audit(alphabet: str, reports: dict[str, tuple[Claim, ...]], faults: int = 0) -> Result:
    """Finiteness must hold for every consistent deletion of at most faults sources."""
    if not isinstance(alphabet, str) or len(set(alphabet)) != len(alphabet):
        raise ValueError("alphabet must be a string of distinct buttons")
    if type(faults) is not int or faults < 0 or not isinstance(reports, dict):
        raise ValueError("expected a nonnegative fault budget and a source mapping")
    for name, group in reports.items():
        if not isinstance(name, str) or not name.strip() or not isinstance(group, tuple):
            raise ValueError("group claims by named source")
        for c in group:
            if not isinstance(c, Claim) or type(c.same) is not bool:
                raise ValueError("a comparison needs an explicit Boolean")
            for w in (c.left, c.right):
                if not isinstance(w, str) or not set(w) <= set(alphabet):
                    raise ValueError("path uses an undeclared button")

    best = Result("inconsistent", None)
    for k in range(min(faults, len(reports)) + 1):
        for dropped in combinations(sorted(reports), k):
            claims = [c for s, group in reports.items() if s not in dropped for c in group]
            graph = _branch(alphabet, claims)
            if graph is None:
                continue
            if graph.gap() is not None:
                return Result("undetermined", None, dropped, graph)
            size = len(graph.classes)
            if best.upper is None or size > best.upper:
                best = Result("finite", size, dropped, graph)
    return best


if __name__ == "__main__":
    loops = {"one": (Claim("a", "", True), Claim("bb", "", True))}
    edge = {"two": (Claim("ba", "b", True),)}
    sources = {"two": (Claim("aa", "", True),), "three": (Claim("aaa", "", True),)}
    for case, result in (
        ("open", audit("ab", loops)),
        ("closed", audit("ab", {**loops, **edge})),
        ("extra button", audit("abc", {**loops, **edge})),
        ("one possible fault", audit("a", sources, faults=1)),
    ):
        print(case, result)
