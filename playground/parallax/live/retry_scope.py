"""One skill, no artifacts. Compare retrying the last application with retrying the aggregate."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Outcome:
    status: str
    searches: int

    def __post_init__(self):
        if self.status not in ("COMPLETED", "PARTIAL", "FAILED"):
            raise ValueError("Expected an attempted application.")
        if type(self.searches) is not int or self.searches < 0:
            raise ValueError("Expected a nonnegative integer search count.")


def _aggregate(applications):
    """Agreeing statuses survive. Mixed application outcomes are partial."""
    statuses = {app.status for app in applications}
    if not statuses:
        raise ValueError("Nothing to retry.")
    status = next(iter(statuses)) if len(statuses) == 1 else "PARTIAL"
    return Outcome(status, sum(app.searches for app in applications))


def _retry_latest(applications, retry):
    """Only the latest application changes status. All searches still count."""
    *earlier, last = applications
    return _aggregate([*earlier, Outcome(retry.status, last.searches + retry.searches)])


def assess_scope(applications, retry):
    """A matching final status on one history alone cannot establish scope."""
    applications = tuple(applications)
    stored = _aggregate(applications)
    uninterrupted = _retry_latest(applications, retry)
    restored = _retry_latest([stored], retry)
    return stored, uninterrupted, restored


# Each pair shares the same retry and stored outcome. The second pair also
# fixes the application count and the entire latest application.
FAILED = Outcome("FAILED", 1)
COMPLETED = Outcome("COMPLETED", 1)
PARTIAL = Outcome("PARTIAL", 1)
PAIRS = {
    "ÆLYSIA": ((Outcome("FAILED", 2),), (FAILED, FAILED)),
    "equal-count": ((COMPLETED, FAILED), (PARTIAL, FAILED)),
}


def check_scope():
    """Check the two witnesses, including the row that matches by coincidence."""
    for name, (left, right) in PAIRS.items():
        rows = [assess_scope(history, COMPLETED) for history in (left, right)]
        stored, live, _ = rows[0]
        other, other_live, _ = rows[1]
        if stored != other or live.status == other_live.status:
            raise ValueError(f"{name} no longer demonstrates ambiguous retry scope")
        print(f"{name} | stored: {stored.status}, {stored.searches} searches | "
              "retry scope: ambiguous")
        for history, (_, live, restored) in zip((left, right), rows):
            if live.searches != 3 or restored != Outcome("COMPLETED", 3):
                raise ValueError(f"Unexpected retry outcome for {history}")
            prefix = " + ".join(app.status for app in history)
            print(f"  {prefix} | uninterrupted: {live.status} | "
                  f"aggregate restore: {restored.status} | searches: {live.searches} each")
