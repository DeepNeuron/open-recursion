"""Synthetic consent traces. No brokers, accounts, orders or external effects."""

from dataclasses import dataclass
from enum import Enum


class Event(Enum):
    PREVIEW_A = "preview A"
    PREVIEW_B = "preview B"
    YES_A = "confirm A"
    YES_B = "confirm B"
    OLD_YES = "delayed confirmation"
    REVOKE = "withdraw"
    LAPSE = "deadline or required condition lapsed"
    READ = "estimate only"
    CHECK_A = "consume A"
    CHECK_B = "consume B"


@dataclass(frozen=True)
class Receipt:
    terms: str
    revision: int


@dataclass(frozen=True)
class State:
    revision: int = 0
    preview: str | None = None
    approved: Receipt | None = None

    def confirm(self, receipt: Receipt) -> "State":
        if self.preview is None or receipt != Receipt(self.preview, self.revision):
            return self
        return State(self.revision, self.preview, receipt)

    def invalidate(self) -> "State":
        return State(self.revision + 1)

    def check(self, requested: str) -> tuple["State", bool]:
        # Abstract atomic consume. True records a synthetic observation only.
        if (requested == self.preview and self.approved == Receipt(requested, self.revision)):
            return self.invalidate(), True
        return self, False


def step(state: State, event: Event) -> tuple[State, bool]:
    """A/B represent distinct complete instructions, never ticker symbols."""
    if event in (Event.PREVIEW_A, Event.PREVIEW_B):
        terms = "A" if event is Event.PREVIEW_A else "B"
        return State(state.revision + 1, terms), False
    if event in (Event.YES_A, Event.YES_B, Event.OLD_YES):
        terms = "B" if event is Event.YES_B else "A"
        revision = state.revision - int(event is Event.OLD_YES)
        return state.confirm(Receipt(terms, revision)), False
    if event in (Event.REVOKE, Event.LAPSE):
        return state.invalidate(), False
    if event is Event.READ:
        return state, False
    if event in (Event.CHECK_A, Event.CHECK_B):
        return state.check("A" if event is Event.CHECK_A else "B")
    raise ValueError("unrecognized event")


def trace(events: tuple[Event, ...]) -> tuple[int, ...]:
    state = State()
    accepted = []
    for index, event in enumerate(events):
        state, ok = step(state, event)
        if ok:
            accepted.append(index)
    return tuple(accepted)
