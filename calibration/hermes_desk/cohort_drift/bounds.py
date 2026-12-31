"""Worst possible change in a uniform rate with fixed binary outcomes."""

from collections.abc import Hashable, Iterable
from fractions import Fraction


def _roster(ids: Iterable[Hashable]) -> set[Hashable]:
    if isinstance(ids, (str, bytes)):
        raise TypeError("pass a collection of IDs, not a single string")
    seen = set()
    for key in ids:
        if key in seen:
            raise ValueError(f"duplicate ID {key!r}")
        seen.add(key)
    if not seen:
        raise ValueError("an empty roster has no rate")
    return seen


def arm_bound(old: Iterable[Hashable], new: Iterable[Hashable]) -> Fraction:
    """Sharp absolute drift for one arm. Add the two arms for unpaired lift."""
    a, b = _roster(old), _roster(new)
    larger = max(len(a), len(b))
    return Fraction(larger - len(a & b), larger)


def paired_bound(old: Iterable[Hashable], new: Iterable[Hashable]) -> Fraction:
    """Sharp absolute drift in treatment minus control, in proportion units."""
    return 2 * arm_bound(old, new)
