"""Infer unavoidable transfers from a terminal inventory and a preparation bound."""

from functools import lru_cache
from itertools import permutations
from typing import NamedTuple

EDGES = tuple(permutations(range(4), 2))


class Verdict(NamedTuple):
    required: bool  # some change, possibly without any individual forced lane
    forced: int
    group_only: int  # forced lanes with no tight singleton witness


def incoming(group):
    return sum(1 << k for k, (u, v) in enumerate(EDGES)
               if group >> v & 1 and not group >> u & 1)


@lru_cache(maxsize=512)
def demands(final, cap):
    if (len(final) != 4 or any(type(x) is not int or x < 0 for x in final)
            or sum(final) != 8 or type(cap) is not int or cap < 2):
        raise ValueError("expected four counts totalling eight and initial cap >= 2")
    cuts = []
    for group in range(1, 15):
        stock = sum(x for v, x in enumerate(final) if group >> v & 1)
        deficit = stock - cap * group.bit_count()
        # Zero demand can only be tight with zero incoming lanes.
        if deficit > 0:
            cuts.append((group, incoming(group), deficit))
    return cuts


def read(graph, final, cap):
    """Masks index EDGES. None means impossible, so no attribution is licensed."""
    if type(graph) is not int or not 0 <= graph < (1 << len(EDGES)):
        raise ValueError("expected a twelve-bit lane mask")
    cuts = demands(tuple(final), cap)
    forced = single = 0
    for group, lanes, deficit in cuts:
        available = graph & lanes
        count = available.bit_count()
        if deficit > count:
            return None
        if deficit == count:
            forced |= available
            if group.bit_count() == 1:
                single |= available
    return Verdict(bool(cuts), forced, forced & ~single)
