"""Offline reference for a single normalized refund snapshot. No side effects."""

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class Status(Enum):
    UNKNOWN = "unknown"
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CONFLICT = "conflict"


@dataclass(frozen=True)
class Request:
    """Identifiers are opaque and scoped to one provider, merchant and order."""

    provider: str
    merchant: str
    order: str
    request_id: str

    def __post_init__(self) -> None:
        for value in (self.provider, self.merchant, self.order, self.request_id):
            if not isinstance(value, str) or not value.strip():
                raise ValueError("all four request identifiers are required")


@dataclass(frozen=True)
class Observation:
    request: Request
    amount_minor: int
    status: Status

    def __post_init__(self) -> None:
        if type(self.amount_minor) is not int or self.amount_minor <= 0:
            raise ValueError("expected a positive integer in minor units")
        if self.status not in (Status.PENDING, Status.SUCCEEDED, Status.FAILED):
            raise ValueError("expected a normalized provider status")


def classify(target: Request, amount_minor: int, snapshot: Iterable[Observation]) -> Status:
    """Report only what matching rows in one snapshot support.

    Duplicate identical rows are harmless. Amount is a consistency check,
    never a substitute for the request ID. No result grants permission to retry.
    """
    if type(amount_minor) is not int or amount_minor <= 0:
        raise ValueError("expected a positive integer in minor units")
    result = Status.UNKNOWN
    for row in snapshot:
        if row.request != target:
            continue
        if row.amount_minor != amount_minor:
            return Status.CONFLICT
        if result is not Status.UNKNOWN and row.status is not result:
            return Status.CONFLICT
        result = row.status
    return result
