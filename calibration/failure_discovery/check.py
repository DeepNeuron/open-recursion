"""Audit a finite, deterministic invariance claim using partial observations."""

from dataclasses import dataclass
from enum import Enum
from typing import Hashable, Mapping


class Verdict(Enum):
    VIOLATION = "violation"
    UNRESOLVED = "unresolved"
    INVARIANT = "invariant on domain"


@dataclass(frozen=True)
class Witness:
    first: Hashable
    second: Hashable
    first_output: object
    second_output: object


@dataclass(frozen=True)
class Result:
    verdict: Verdict
    witness: Witness | None
    missing: tuple[Hashable, ...]


def audit(groups: Mapping[Hashable, Hashable], reports: Mapping[Hashable, object]) -> Result:
    """Inputs in the same group must have equal outputs. Missing keys are unobserved.

    Supply the domain separately from reports. Group membership is a contract
    premise. Outputs must be stable snapshots with ordinary equality semantics.
    """
    if not groups or not reports.keys() <= groups.keys():
        raise ValueError("need a nonempty domain containing every report key")
    sizes = {}
    for group in groups.values():
        sizes[group] = sizes.get(group, 0) + 1
    missing = tuple(x for x, g in groups.items() if x not in reports and sizes[g] > 1)
    first = {}
    for x, group in groups.items():
        if x not in reports:
            continue
        y = first.setdefault(group, x)
        if y != x and reports[y] != reports[x]:
            return Result(Verdict.VIOLATION, Witness(y, x, reports[y], reports[x]), missing)
    return Result(Verdict.UNRESOLVED if missing else Verdict.INVARIANT, None, missing)
