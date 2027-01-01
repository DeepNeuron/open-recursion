"""Reconstruct a finite reversible orbit from a reset callback and synthesize tests."""

from collections import deque
from dataclasses import dataclass
from typing import Callable

Oracle = Callable[[str], bool]
# a is an involution in the examples. The general solver only assumes that
# each button has a specified inverse (possibly itself).
BUTTONS = {"a": "a", "b": "B", "B": "b"}


def back(word: str, inverse: dict[str, str]) -> str:
    return "".join(inverse[a] for a in reversed(word))


def walk(table: tuple[dict[str, int], ...], i: int, word: str) -> int:
    for a in word:
        i = table[i][a]
    return i


@dataclass(frozen=True)
class Map:
    names: tuple[str, ...]
    edges: tuple[dict[str, int], ...]

    def verify(self, ask: Oracle, inverse: dict[str, str]) -> bool:
        """Replay distinct names, root and closure against the reset oracle."""
        if not self.names or self.names[0] != "" or len(self.names) != len(self.edges):
            return False
        if any(set(w) - inverse.keys() for w in self.names):
            return False
        size = len(self.names)
        for row in self.edges:
            if row.keys() != inverse.keys() or any(
                type(j) is not int or not 0 <= j < size for j in row.values()
            ):
                return False
        for i, (u, row) in enumerate(zip(self.names, self.edges, strict=True)):
            if walk(self.edges, 0, u) != i:
                return False
            for v in self.names[:i]:
                if ask(u + back(v, inverse)) is not False:
                    return False
            for a, j in row.items():
                if ask(u + a + back(self.names[j], inverse)) is not True:
                    return False
        return True


def learn(ask: Oracle, inverse: dict[str, str], *, limit: int) -> Map:
    """Limit counts distinct reset queries. Exhaustion is inconclusive."""
    if any(len(a) != 1 or inverse.get(b) != a for a, b in inverse.items()):
        raise ValueError("buttons must be single characters with paired inverses")
    cache: dict[str, bool] = {}

    def query(w):
        if w not in cache:
            if len(cache) >= limit:
                raise TimeoutError("query budget exhausted before closure")
            result = ask(w)
            if type(result) is not bool:
                raise ValueError("missing or non-Boolean return reading")
            cache[w] = result
        return cache[w]

    names = [""]
    edges = []
    while len(edges) < len(names):
        u = names[len(edges)]
        row = {}
        for a in inverse:
            candidate = u + a
            for j, v in enumerate(names):
                if query(candidate + back(v, inverse)):
                    row[a] = j
                    break
            else:
                row[a] = len(names)
                names.append(candidate)
        edges.append(row)
    result = Map(tuple(names), tuple(edges))
    if not result.verify(query, inverse) or any(
        edges[j][inverse[a]] != i for i, row in enumerate(edges) for a, j in row.items()
    ):
        raise ValueError("map disagrees with return readings or inverse law")
    return result


def separator(model: Map, x: int, y: int) -> str | None:
    """Shortest location-independent predicate distinguishing x, y, if one exists."""
    pending = deque([(x, y, "")])
    seen = {(x, y)}
    while pending:
        i, j, w = pending.popleft()
        for a, p in model.edges[i].items():
            q = model.edges[j][a]
            if (p == x) != (q == y):
                return w + a
            if (p, q) not in seen:
                seen.add((p, q))
                pending.append((p, q, w + a))
    return None


def invent(model: Map) -> str | None:
    """A nonconstant Boolean test must differ somewhere from its value at 0."""
    words = (separator(model, 0, y) for y in range(1, len(model.names)))
    return min((w for w in words if w is not None), key=len, default=None)


def demonstrate() -> None:
    for name, a, b in (
        ("split", (1, 0, 3, 2, 5, 4), (2, 4, 1, 5, 3, 0)),
        ("ring", (3, 4, 5, 0, 1, 2), (1, 2, 3, 4, 5, 0)),
    ):
        actions = {"a": a, "b": b, "B": tuple(b.index(i) for i in range(6))}
        log = []

        def ask(w):
            log.append(w)
            i = 0
            for button in w:
                i = actions[button][i]
            return i == 0

        model = learn(ask, BUTTONS, limit=1000)
        word = invent(model)
        print(name, len(log), "queries,", len(model.names), "locations, test", word)
        if word:
            print([(u, ask(u + word + back(u, BUTTONS))) for u in model.names])


if __name__ == "__main__":
    demonstrate()
