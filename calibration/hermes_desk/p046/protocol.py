"""Pure scoring reference. No participant interface, assignment, IO or permissions."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple

ARMS = ("A", "B", "C")
WAVES = ("baseline", "immediate", "h24", "d7")
# Williams order. Every directed adjacency occurs once per four blocks.
ORDERS = ("1243", "2314", "3421", "4132")
WINDOWS = (None, (0, 10), (1320, 1560), (9360, 10800))
DIMENSIONS = ("trace", "math", "causal", "alternative", "verify", "repair", "scope")
BLOCKS = 24
ITEMS = 4


def index(value, size):
    if type(value) is not int or not 0 <= value < size:
        raise ValueError("index outside design")
    return value


def order(block):
    return ORDERS[index(block, BLOCKS) % len(ORDERS)]


@dataclass(frozen=True)
class Visit:
    form: str
    minute: int  # start relative to the end of the build, floor to minutes
    unaided: bool  # explicit positive attestation required
    marks: tuple  # four tuples of seven adjudicated binary marks


def vector(block, wave, visit):
    """None denotes an absent or ineligible visit. Reject malformed marks."""
    expected = order(block)[index(wave, len(WAVES))]
    if visit is None:
        return None
    if not isinstance(visit, Visit) or type(visit.minute) is not int:
        raise ValueError("malformed visit")
    if visit.form != expected or visit.unaided is not True:
        return None
    window = WINDOWS[wave]
    if window is None:
        if visit.minute >= 0:
            return None
    elif not window[0] <= visit.minute <= window[1]:
        return None
    rows = visit.marks
    if (type(rows) is not tuple or len(rows) != ITEMS
            or any(type(row) is not tuple or len(row) != len(DIMENSIONS)
                   or any(type(bit) is not int or bit not in (0, 1) for bit in row)
                   for row in rows)):
        raise ValueError("expected four complete binary rubrics")
    return tuple(map(sum, zip(*rows)))


def change(block, visits, start, end):
    """Paired signed vector. Never silently replace an absent wave by zero."""
    if len(visits) != 4 or not start < end:
        raise ValueError("expected four ordered slots and an increasing contrast")
    x = vector(block, start, visits[start])
    y = vector(block, end, visits[end])
    if x is None or y is None:
        return None
    return tuple(b - a for a, b in zip(x, y))


def exact_tail(differences):
    """Inclusive upper tail under equiprobable within-block swaps, ties retained."""
    if not differences:
        raise ValueError("no contrasts")
    counts = Counter({0: 1})
    for d in differences:
        if type(d) is not int or abs(d) > 2 * ITEMS:
            raise ValueError("invalid gain difference")
        nxt = Counter()
        for subtotal, n in counts.items():
            nxt[subtotal + d] += n
            nxt[subtotal - d] += n
        counts = nxt
    observed = sum(differences)
    return Fraction(sum(n for value, n in counts.items() if value >= observed),
                    2 ** len(differences))


class Contrast(NamedTuple):
    lower: Fraction
    upper: Fraction
    pairs: int
    p: Fraction | None

    @property
    def passes(self):
        return (self.p is not None and self.p <= Fraction(1, 40)
                and self.pairs == BLOCKS and self.lower >= Fraction(1, 2))


def _gain(block, visits):
    if not isinstance(visits, tuple) or len(visits) != 4:
        raise ValueError("expected four slots per assignment")
    scores = [vector(block, w, visit) for w, visit in enumerate(visits)]
    if scores[0] is None:
        raise ValueError("baseline required before randomization")
    j = DIMENSIONS.index("causal")
    before = scores[0][j]
    if scores[3] is None:
        return -before, ITEMS - before
    d = scores[3][j] - before
    return d, d


def primary(panel):
    """Map of (block, assigned arm) to four slots. Preserve every assignment."""
    if (type(panel) is not dict
            or any(type(k) is not tuple or len(k) != 2 or type(k[0]) is not int
                   for k in panel)
            or set(panel) != {(i, a) for i in range(BLOCKS) for a in ARMS}):
        raise ValueError("expected the complete matched roster")
    gains = {(i, a): _gain(i, v) for (i, a), v in panel.items()}
    contrasts = {}
    for comparator in ("A", "B"):
        bounds = []
        for i in range(BLOCKS):
            lo, hi = gains[i, "C"]
            other_lo, other_hi = gains[i, comparator]
            bounds.append((lo - other_hi, hi - other_lo))
        matched = [lo for lo, hi in bounds if lo == hi]
        contrasts[comparator] = Contrast(
            Fraction(sum(lo for lo, _ in bounds), BLOCKS),
            Fraction(sum(hi for _, hi in bounds), BLOCKS),
            len(matched),
            exact_tail(matched) if len(matched) == BLOCKS else None,
        )
    if any(c.p is None for c in contrasts.values()):
        return "incomplete", contrasts
    if all(c.passes for c in contrasts.values()):
        return "meets both thresholds", contrasts
    return "thresholds unmet", contrasts
