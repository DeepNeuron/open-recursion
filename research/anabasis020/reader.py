"""ANABASIS-020. Exact answers from partial transition records."""

from functools import lru_cache
from typing import NamedTuple

SITES = "IJXY"


class Answers(NamedTuple):
    paths: frozenset[str]
    masks: frozenset[int]  # Bit zero is the first step. Zero mask means no effect.


@lru_cache(maxsize=4096)
def _extend(start, archive, horizon):
    """Branch only at an unknown edge. Reuse its choice on every revisit."""
    links = dict(archive)

    def visit(site, path):
        if len(path) == horizon:
            yield path
        elif site in links:
            following = links[site]
            yield from visit(following, path + following)
        else:
            for following in SITES:
                links[site] = following
                yield from visit(following, path + following)
            del links[site]

    return frozenset(visit(start, ""))


def infer(start: str, record: dict[str, str], observed: str, *, pulse=False) -> Answers:
    """Empty sets reject the model. Each nonempty set is a joint answer."""
    if not observed or any(x not in tuple(SITES) for x in
                           (start, *record, *record.values(), *observed)):
        raise ValueError("expected one start, valid transitions and a nonempty word")
    links = record.copy()
    if pulse:
        # The first transition out of start is precisely the one under test.
        for source, target in zip(observed, observed[1:]):
            if links.setdefault(source, target) != target:
                return Answers(frozenset(), frozenset())
    paths = _extend(start, tuple(sorted(links.items())), len(observed))
    masks = frozenset(
        sum(1 << i for i, (a, b) in enumerate(zip(path, observed)) if a != b)
        for path in paths
    )
    return Answers(paths, masks)
