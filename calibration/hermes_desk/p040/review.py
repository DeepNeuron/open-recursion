"""Two separate views. No persistence, group queries about people or actuation."""
from dataclasses import dataclass
from enum import Enum
from threading import Lock
from time import monotonic

from ..p039.protocol import BANKS, BUDGET, DIGITS, consistent


class Guide(Enum):
    CHECK = "Check the public readings independently. Dissent and abstention remain available."
    OPEN = "Several mappings fit. Leave the question open or request another independent test."
    INVALID = "The evidence is inconsistent. Check the source before drawing a conclusion."


def group_guide(bank, readings):
    """Only an already public experiment. Never send private inputs to this function."""
    if type(bank) is not int or bank not in range(len(BANKS)):
        raise ValueError("Unknown instrument")
    if type(readings) is not tuple or len(readings) > BUDGET:
        raise ValueError("Expected a public experiment")
    seen = set()
    for item in readings:
        if type(item) is not tuple or len(item) != 2:
            raise ValueError("Invalid reading")
        digit, bit = item
        if (type(digit) is not str or len(digit) != 1 or digit not in DIGITS
                or digit in seen or type(bit) is not int or bit not in (0, 1)):
            raise ValueError("Invalid reading")
        seen.add(digit)
    n = len(consistent(bank, readings))
    return Guide.INVALID if not n else Guide.CHECK if n == 1 else Guide.OPEN


@dataclass(frozen=True)
class Summary:
    opportunities: int
    misses: int
    reversals: int
    unresolved: int
    median_ms: float


class SelfReview:
    """One local, short-lived review of one fixed synthetic role.

    The trusted host supplies distinct opaque identity, authorization and
    session objects after authentication. Never take these from request JSON.
    This is a reference policy inside a trusted process, not process isolation.
    """
    def __init__(self, seat, owner, authority, session, *, clock=monotonic):
        from .history import SEATS
        keys = (owner, authority, session)
        if (seat not in SEATS or not all(type(k) is object for k in keys)
                or len(set(keys)) != 3):
            raise ValueError("Expected distinct host capabilities and a fixture")
        self._seat, self._owner, self._authority, self._session = seat, *keys
        self._clock = clock
        self._lock = Lock()
        self._state = "closed"
        self._until = 0

    def opt_in(self, owner, authority, session, *, purpose, consent=False):
        with self._lock:
            if (self._state != "closed" or owner is not self._owner
                    or authority is not self._authority or session is not self._session
                    or type(purpose) is not str or purpose != "self-review" or consent is not True):
                return False
            self._until = self._clock() + 60
            self._state = "active"
            return True

    def revoke(self, principal):
        with self._lock:
            if principal is self._owner or principal is self._authority:
                self._state = "ended"

    def read(self, owner, session, *, purpose):
        with self._lock:
            if (self._state != "active" or owner is not self._owner or session is not self._session
                    or type(purpose) is not str or purpose != "self-review"):
                return None
            self._state = "reading"
            if self._clock() >= self._until:
                self._state = "ended"
                return None
        from .history import diagnose
        r = diagnose(self._seat)["examples"]
        with self._lock:
            allowed = self._state == "reading" and self._clock() < self._until
            self._state = "ended"
        if allowed:
            return Summary(3 * r["paths"], r["missed"], r["relapse"],
                           r["censored"], r["median_ms"])
        return None
