"""Trace downstream evidence and classify new failures in a fixed scenario."""

from collections import deque
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Record:
    # Outgoing links are confirmed. Only a complete record rules out more.
    consumers: tuple[str, ...] = ()
    complete: bool = False
    before: bool | None = None
    after: bool | None = None


@dataclass(frozen=True)
class Report:
    verdict: Literal["regression", "unresolved", "excluded"]
    witnesses: tuple[tuple[str, ...], ...]
    open_links: tuple[str, ...]
    uncertain_outcomes: tuple[str, ...]


def _check_name(value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a nonempty node name")


def discover(source: str, records: dict[str, Record]) -> Report:
    """Return one shortest path per confirmed regression, retaining all gaps.

    An absent record is open with unknown outcomes. The input must refer to
    the same scenario on both revisions, with True meaning a passing check.
    """
    _check_name(source)
    for name, row in records.items():
        _check_name(name)
        if not isinstance(row, Record) or not isinstance(row.consumers, tuple):
            raise TypeError("expected a Record with a tuple of consumer names")
        for child in row.consumers:
            _check_name(child)
        if type(row.complete) is not bool or any(
            value is not None and type(value) is not bool for value in (row.before, row.after)
        ):
            raise TypeError("invalid completeness or outcome flag")

    pending = deque([source])
    parent: dict[str, str | None] = {source: None}
    witnesses = []
    open_links = []
    uncertain = []
    while pending:
        node = pending.popleft()
        row = records.get(node, Record())
        if not row.complete:
            open_links.append(node)
        if row.before is True and row.after is False:
            path = []
            cursor = node
            while cursor is not None:
                path.append(cursor)
                cursor = parent[cursor]
            witnesses.append(tuple(reversed(path)))
        elif row.before is not False and row.after is not True:
            uncertain.append(node)
        for child in row.consumers:
            if child not in parent:
                parent[child] = node
                pending.append(child)

    verdict = "regression" if witnesses else "unresolved" if open_links or uncertain else "excluded"
    return Report(verdict, tuple(witnesses), tuple(open_links), tuple(uncertain))
