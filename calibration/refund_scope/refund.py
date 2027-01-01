"""Synthetic policy for one full refund per order. No payment adapter."""

from dataclasses import dataclass
from enum import Enum


class Effect(Enum):
    UNPAID = "not_refunded"
    PAID = "refunded"
    UNKNOWN = "unresolved"


@dataclass(frozen=True)
class Terms:
    order: str
    recipient: str
    amount_minor: int
    currency: str


@dataclass(frozen=True)
class Snapshot:
    terms: Terms
    effect: Effect
    note: str = ""


@dataclass
class Request:
    request_id: str
    reviewed: Terms
    expires_at: int
    status: str = "pending"

    def answer(self, request_id: str, now: int, approved: bool) -> None:
        """Consume the first matching, timely answer in this serial model."""
        if request_id != self.request_id or self.status != "pending":
            return
        if now >= self.expires_at:
            self.status = "expired"
        elif approved is True:
            self.status = "approved"
        elif approved is False:
            self.status = "denied"

    def dispatch(self, now: int, current: Snapshot) -> bool:
        """Recheck immediately before counting one simulated dispatch."""
        if self.status != "approved":
            return False
        if now >= self.expires_at:
            self.status = "expired"
        elif current.terms != self.reviewed:
            self.status = "reapprove"
        elif current.effect is Effect.PAID:
            self.status = "already_refunded"
        elif current.effect is not Effect.UNPAID:
            self.status = "reconcile"
        else:
            self.status = "dispatched"
            return True
        return False
