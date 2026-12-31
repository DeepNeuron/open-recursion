"""Synthesis by repairing failed substitutions. Only binary experimental replies."""

from dataclasses import dataclass
from itertools import product


def words(keys, depth):
    for size in range(depth + 1):
        for w in product(keys, repeat=size):
            yield "".join(w)


@dataclass(frozen=True)
class Split:
    # The existing observations cannot distinguish u from v.
    u: str
    v: str
    before: str
    after: str
    classes: int


@dataclass(frozen=True)
class Algebra:
    representatives: tuple[str, ...]
    table: tuple[tuple[int, ...], ...]
    light: tuple[bool, ...]
    atoms: dict[str, int]
    splits: tuple[Split, ...]
    probes: tuple[tuple[str, bool], ...]

    def encode(self, w):
        state = 0
        for x in w:
            state = self.table[state][self.atoms[x]]
        return state

    def predict(self, w):
        return self.light[self.encode(w)]


def discover(ask, depth, keys="ab"):
    """Refine experiments until fragments in the finite bank compose.

    A successful return says nothing yet about an unprobed apparatus.
    """
    if depth < 1 or not keys or len(set(keys)) != len(keys):
        raise ValueError("need distinct keys and depth >= 1")
    bank = tuple(words(keys, depth))
    probes = {}
    contexts = [("", "")]
    log = []

    def read(w):
        if w not in probes:
            probes[w] = ask(w)
        return probes[w]

    def signature(w):
        return tuple(read(l + w + r) for l, r in contexts)

    def attempt():
        labels = {}
        representatives = []
        for w in bank:
            sig = signature(w)
            if sig not in labels:
                labels[sig] = len(labels)
                representatives.append(w)
        ids = {w: labels[signature(w)] for w in bank}
        for u in bank:
            v = representatives[ids[u]]
            if u == v:
                continue
            for t in bank:
                for l, r in contexts:
                    for a, b in ((l, t + r), (l + t, r)):
                        if read(a + u + b) != read(a + v + b):
                            return Split(u, v, a, b, len(labels))
        try:
            table = tuple(
                tuple(labels[signature(u + v)] for v in representatives)
                for u in representatives
            )
        except KeyError as e:
            raise ValueError("bank does not cover products") from e
        n = len(labels)
        if any(
            table[table[i][j]][k] != table[i][table[j][k]]
            for i, j, k in product(range(n), repeat=3)
        ):
            raise ValueError("nonassociative sample")
        return Algebra(
            tuple(representatives),
            table,
            tuple(map(read, representatives)),
            {x: ids[x] for x in keys},
            tuple(log),
            tuple(probes.items()),
        )

    while True:
        result = attempt()
        if isinstance(result, Algebra):
            if any(result.predict(w) != v for w, v in result.probes):
                raise ValueError("candidate contradicts recorded observations")
            return result
        log.append(result)
        contexts.append((result.before, result.after))
