"""Recover every admissible event coordinate from an unordered archive."""

from itertools import combinations
from typing import NamedTuple

Path = tuple[int, ...]


class Law(NamedTuple):
    register: int
    source: int
    inverted: int
    mode: str


class Answer(NamedTuple):
    local: frozenset[Path]
    recording: frozenset[tuple[Path, Law]]
    symmetric: frozenset[Path]

    @property
    def directed(self):
        return frozenset(path for path, _ in self.recording)


def separations(path: Path) -> tuple[int, ...]:
    """Canonical pair names use numeric order only to index the answers."""
    rank = {x: i for i, x in enumerate(path)}
    return tuple(abs(rank[x] - rank[y]) for x, y in combinations(sorted(rank), 2))


def _paths(events, register):
    # Deleting this column must leave distinct states. Edges have no arrow.
    mask = 31 ^ (1 << register)
    if len({x & mask for x in events}) != len(events):
        return
    neighbors = {x: {y for y in events if ((x ^ y) & mask).bit_count() == 1}
                 for x in events}

    def extend(path, remaining):
        if not remaining:
            yield path
            return
        for y in neighbors[path[-1]] & remaining:
            yield from extend(path + (y,), remaining - {y})

    for x in events:
        yield from extend((x,), events - {x})


def _copies(path, register):
    for source in range(5):
        if source == register:
            continue
        for offset, mode in enumerate(("now", "lag")):
            # Every comparable pair must agree on one polarity.
            polarity = ((path[offset] >> register) ^ (path[0] >> source)) & 1
            if all((((y >> register) ^ (x >> source)) & 1) == polarity
                   for x, y in zip(path, path[offset:])):
                yield Law(register, source, polarity, mode)


def infer(archive) -> Answer:
    events = frozenset(archive)
    if len(events) != 6 or any(type(x) is not int or not 0 <= x < 32 for x in events):
        raise ValueError("expected a set of six distinct five-bit snapshots")
    local, recording, symmetric = set(), set(), set()
    for register in range(5):
        for path in _paths(events, register):
            local.add(path)
            for law in _copies(path, register):
                recording.add((path, law))
                symmetric.add(path)
                if law.mode == "lag":
                    symmetric.add(path[::-1])
    return Answer(frozenset(local), frozenset(recording), frozenset(symmetric))
