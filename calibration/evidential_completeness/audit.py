"""Finite observation channels. Each case can emit several different reports."""

from dataclasses import dataclass
from typing import Hashable, Iterable


@dataclass(frozen=True)
class Case:
    name: str
    conforms: bool
    reports: frozenset[Hashable]


@dataclass(frozen=True)
class Collision:
    passing_case: str
    failing_case: str
    report: Hashable


@dataclass(frozen=True)
class Audit:
    good: frozenset[Hashable]
    bad: frozenset[Hashable]
    collisions: tuple[Collision, ...]

    def classify(self, report: Hashable) -> str:
        if report in self.good:
            return "Ambiguous" if report in self.bad else "Pass"
        return "Fail" if report in self.bad else "Unmodeled"

    @property
    def separable(self) -> bool:
        return not self.collisions


def audit(cases: Iterable[Case]) -> Audit:
    """Retain one witness pair per shared report. Never drop a missing channel."""
    owners = {True: {}, False: {}}
    names = set()
    for case in cases:
        if not isinstance(case.name, str) or not case.name.strip() or case.name in names:
            raise ValueError("case names must be nonblank and unique")
        names.add(case.name)
        if type(case.conforms) is not bool or not isinstance(case.reports, frozenset):
            raise ValueError("expected a boolean label and a frozen set of reports")
        if not case.reports or None in case.reports:
            raise ValueError("each case needs at least one modeled report")
        for report in case.reports:
            owners[case.conforms].setdefault(report, case.name)
    good, bad = owners[True], owners[False]
    if not good or not bad:
        raise ValueError("include both conforming and failing controls")
    return Audit(
        frozenset(good), frozenset(bad),
        tuple(Collision(good[r], bad[r], r) for r in good if r in bad),
    )


def uncovered(controls: Audit, expanded: Audit) -> frozenset[Hashable]:
    """Reports for which rejection does not follow from rejecting controls alone.

    Both audits must use the same observation procedure and report vocabulary.
    A gap invalidates that inference even if a particular rule rejects the report.
    """
    return expanded.bad - controls.bad
