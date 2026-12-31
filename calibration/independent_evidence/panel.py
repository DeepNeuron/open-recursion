"""Exact committee selection for small, explicit families of possible fault sets."""

from collections.abc import Iterable, Mapping
from itertools import combinations, combinations_with_replacement


class Panel:
    """Labels are distinct nonempty strings. Include all allowed fault scenarios.

    An allowed set lists the sources that may be wrong together. Any subset
    can still tell the truth. No implicit singleton or majority assumptions.
    """

    def __init__(self, names: Iterable[str], scenarios: Iterable[Iterable[str]]):
        if isinstance(names, str) or isinstance(scenarios, str):
            raise TypeError("supply source labels and fault sets separately")
        self.names = tuple(names)
        if not self.names or any(type(s) is not str or not s for s in self.names):
            raise ValueError("nonempty string labels required")
        if len(self.names) != len(set(self.names)):
            raise ValueError("duplicate source")
        self.faults = []
        for group in scenarios:
            if isinstance(group, str):
                raise TypeError("each fault set must be a collection of labels")
            bad = frozenset(group)
            if not bad.issubset(self.names):
                raise ValueError("unknown source")
            self.faults.append(bad)
        if not self.faults:
            raise ValueError("no scenarios supplied, use [set()] for no faults")

    def collision(self, asked: Iterable[str]):
        """Return two fault sets supporting opposite truths, or None."""
        if isinstance(asked, str):
            raise TypeError("supply a collection of labels")
        selected = frozenset(asked)
        if not selected.issubset(self.names):
            raise ValueError("unknown source")
        for f, g in combinations_with_replacement(self.faults, 2):
            if selected <= f | g:
                return f, g
        return None

    def minimum(self) -> tuple[str, ...] | None:
        """One smallest fixed committee, in input order. Worst case exponential."""
        if self.collision(self.names) is not None:
            return None
        for n in range(1, len(self.names) + 1):
            for group in combinations(self.names, n):
                if self.collision(group) is None:
                    return group
        raise AssertionError("full committee already checked")

    def decide(self, reports: Mapping[str, bool]) -> str:
        """Classify a partial transcript. Omitted reports supply no evidence."""
        if not set(reports).issubset(self.names):
            raise ValueError("unknown source")
        if any(type(v) is not bool for v in reports.values()):
            raise ValueError("reports must be Boolean")
        supported = {
            t
            for t in (False, True)
            if any(
                all(s in bad or v == t for s, v in reports.items())
                for bad in self.faults
            )
        }
        if not supported:
            return "inconsistent"
        if len(supported) == 2:
            return "unresolved"
        return "true" if True in supported else "false"
