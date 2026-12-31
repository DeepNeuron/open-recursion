"""Symbolic replay. Inputs are calibrated rows, never the unknown run-time row."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Probe:
    readings: tuple
    predictions: tuple
    histogram: tuple
    split: int
    kinds: int
    extended: int


def calibrate(actions, readings):
    """Return a deterministic decoder and the pair types present in the table."""
    actions, readings = tuple(actions), tuple(readings)
    if not actions or len(actions) != len(readings):
        raise ValueError("need one action per calibrated reading")
    votes = {}
    for r, a in zip(readings, actions):
        votes.setdefault(r, Counter())[a] += 1
    decoder = {r: max(c, key=lambda a: (c[a], a)) for r, c in votes.items()}
    count = Counter(actions)
    kinds = extended = split = 0
    for i, j in combinations(range(len(actions)), 2):
        same = readings[i] == readings[j]
        kind = 2*same + (actions[i] == actions[j])
        split += not same
        kinds |= 1 << kind
        frequency = count[actions[i]] == count[actions[j]]
        extended |= 1 << (kind + 4*frequency)
    return Probe(readings, tuple(decoder[r] for r in readings),
                 tuple(sorted(c.total() for c in votes.values())), split, kinds, extended)


def candidates(history, richer=False):
    """Exhaust the truth tables. Veto when any distinct row pair matches."""
    return [m for m in range(256 if richer else 16)
            if all(bool(m & (p.extended if richer else p.kinds)) == failed
                   for p, failed in history)]


def only(masks):
    if len(masks) != 1:
        raise ValueError("history does not identify a unique rule")
    return masks[0]


def selectors(history, actions):
    rule = only(candidates(history))
    reverse = only(candidates([(p, not failed) for p, failed in history]))
    counts = {}
    for p, failed in history:
        counts.setdefault(p.histogram, set()).add(failed)

    def rank(veto):
        # Lexicographic: avoid veto, then distinguish as many pairs as possible.
        # When both fail this is exactly the original ranking.
        return lambda p: (not bool(veto(p)), p.split)

    return {
        "none": lambda p: p.split,
        "histogram": rank(lambda p: counts.get(p.histogram) == {True}),
        "history": rank(lambda p: p.kinds & rule),
        "swapped": rank(lambda p: p.kinds & reverse),
        "equal_frequency": rank(lambda p: p.extended & (rule << 4)),
        "planner": lambda p: sum(a == b for a, b in zip(actions, p.predictions, strict=True))
    }
