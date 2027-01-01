"""One-sided evidence about a single deterministic trajectory."""

from dataclasses import dataclass
from typing import Literal

Pair = tuple[int, int]
Reports = dict[str, tuple[Pair, ...]]
Verdict = Literal["same", "different", "unknown", "inconsistent"]


@dataclass(frozen=True, order=True)
class Orbit:
    """States 0,...,size-1 in visit order. The next state is tail."""

    size: int
    tail: int

    def __post_init__(self):
        if type(self.size) is not int or type(self.tail) is not int or not 0 <= self.tail < self.size:
            raise ValueError("expected 0 <= tail < size")

    def state(self, t: int) -> int:
        if type(t) is not int or t < 0:
            raise ValueError("expected a nonnegative time")
        if t < self.size:
            return t
        return self.tail + (t - self.tail) % (self.size - self.tail)

    def same(self, i: int, j: int) -> bool:
        return self.state(i) == self.state(j)


@dataclass(frozen=True)
class Assessment:
    survivors: tuple[Orbit, ...]

    def verdict(self, i: int, j: int) -> Verdict:
        values = {x.same(i, j) for x in self.survivors}
        if not values:
            return "inconsistent"
        if len(values) == 2:
            return "unknown"
        return "same" if True in values else "different"


def conflicts(model: Orbit, sources: Reports) -> tuple[str, ...]:
    """One source costs at most one fault, even if all its reports are false."""
    return tuple(s for s, pairs in sources.items() if any(model.same(i, j) for i, j in pairs))


def infer(bound: int, sources: Reports, faults: int) -> Assessment:
    """No probabilities, independence, or positive reports. Silence is free."""
    if type(bound) is not int or bound < 1 or type(faults) is not int or faults < 0:
        raise ValueError("positive state bound and nonnegative source budget required")
    if not isinstance(sources, dict):
        raise ValueError("group all difference reports by source")
    for key, pairs in sources.items():
        if not isinstance(key, str) or not key.strip() or not isinstance(pairs, tuple):
            raise ValueError("expected a source name and a tuple of pairs")
        for pair in pairs:
            if (not isinstance(pair, tuple) or len(pair) != 2
                    or any(type(t) is not int for t in pair) or not 0 <= pair[0] < pair[1]):
                raise ValueError("report times must be strictly increasing natural numbers")
    models = (Orbit(n, a) for n in range(1, bound + 1) for a in range(n))
    return Assessment(tuple(x for x in models if len(conflicts(x, sources)) <= faults))


EXAMPLE = {f"source-{g}": ((5, 5 + g),) for g in (3, 4, 15, 20)}


if __name__ == "__main__":
    for bound, sources in (
        (6, EXAMPLE),
        (7, EXAMPLE),
        (6, {"even": ((5, 9), (5, 25)), "three": ((5, 8),), "fifteen": ((5, 20),)}),
        (6, {**EXAMPLE, "false": ((0, 6),)}),
    ):
        result = infer(bound, sources, 1)
        print(bound, len(sources), result.verdict(0, 6), result.survivors)
