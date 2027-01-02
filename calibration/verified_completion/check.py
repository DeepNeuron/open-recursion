"""Offline audit of normalized, unresolved observations. No host or agent calls."""

from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    PASS = "Pass"
    FAIL = "Fail"
    BLOCKED = "Blocked"
    UNRUN = "Unrun"


@dataclass(frozen=True)
class Scope:
    head: str
    revision: str  # Use the identity of the specific requirements snapshot.


@dataclass(frozen=True)
class Row:
    scope: Scope
    proof: str
    status: Status


@dataclass(frozen=True)
class Audit:
    missing: frozenset[str]
    blocked: frozenset[str]
    unrun: frozenset[str]
    failed: frozenset[str]
    conflicting: frozenset[str]

    @property
    def verdict(self) -> str:
        if self.failed:
            return "Fail"
        if self.missing or self.blocked or self.unrun:
            return "Unknown"
        return "Pass"


def audit(scope: Scope, required: tuple[str, ...], rows: tuple[Row, ...]) -> Audit:
    """The caller supplies an authoritative proof list independently of the report."""
    if not required or len(set(required)) != len(required):
        raise ValueError("need a nonempty list of unique proof IDs")
    for value in (scope.head, scope.revision, *required):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("missing target identity or proof ID")

    observations = {proof: set() for proof in required}
    for row in rows:
        if row.proof in observations and row.scope == scope:
            if not isinstance(row.status, Status):
                raise ValueError("unknown status")
            observations[row.proof].add(row.status)

    def with_status(status):
        return frozenset(p for p, seen in observations.items() if status in seen)

    failures = with_status(Status.FAIL)
    return Audit(
        missing=frozenset(p for p, seen in observations.items() if not seen),
        blocked=with_status(Status.BLOCKED),
        unrun=with_status(Status.UNRUN),
        failed=failures,
        conflicting=failures & with_status(Status.PASS),
    )
