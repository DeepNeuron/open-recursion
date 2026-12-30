"""Two local agents. The calibrator only receives pairs of local names."""
from itertools import permutations

SLOTS = (0, 1, 2)
DICTS = tuple(permutations(SLOTS))


def repair(events):
    events = tuple(events)
    if any(i not in SLOTS or j not in SLOTS for i, j in events):
        raise ValueError("unknown slot")
    live = tuple(p for p in DICTS if all(p[i] == j for i, j in events))
    if not live:
        raise ValueError("inconsistent calibration")
    return live


def decide(own, other, live):
    """Return consensus on existence and all fixed executable local pairs."""
    if not live or any(p not in DICTS for p in live):
        raise ValueError("need at least one valid dictionary")
    if own not in range(8) or other not in range(8):
        raise ValueError("expected three-bit records")
    routes = [{(i, p[i]) for i in SLOTS if own & (1 << i) and other & (1 << p[i])}
              for p in live]
    answer = "yes" if all(routes) else "unknown" if any(routes) else "no"
    return answer, frozenset.intersection(*(frozenset(r) for r in routes))


def exchange(a, b, events):
    events = tuple(events)
    forward = repair(events)
    backward = repair((j, i) for i, j in events)
    left, pairs = decide(a, b, forward)
    right, reverse = decide(b, a, backward)
    if left != right or pairs != {(j, i) for i, j in reverse}:
        raise ValueError("agents disagree")
    return left, pairs


def feature(code, a, b):
    """On aligned inputs sum the chosen local predicate; bit index is 2*a+b."""
    return sum((code >> (2 * ((a >> i) & 1) + ((b >> i) & 1))) & 1 for i in SLOTS)


def discover():
    # Begin with unlabeled physical pairs. Search for a third coordinate
    # refining the two margins up to joint renaming. No goal label is used.
    rows = [(a, b) for a in range(8) for b in range(8)]
    def orbit(a, b):
        return tuple(sorted(((a >> i) & 1, (b >> i) & 1) for i in SLOTS))
    classes = {orbit(a, b) for a, b in rows}
    winners = []
    for code in range(16):
        values = {(a.bit_count(), b.bit_count(), feature(code, a, b)) for a, b in rows}
        if len(values) == len(classes):
            winners.append(code)
    return winners
