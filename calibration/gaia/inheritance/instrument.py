"""Complete turnover with persistent practices, fresh drift and effective renewal."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Handoff:
    renewed: frozenset[int]
    drift: int = 1

    def __post_init__(self) -> None:
        if type(self.drift) is not int or self.drift < 0:
            raise ValueError("drift must be a nonnegative integer")
        if type(self.renewed) is not frozenset or any(
            type(i) is not int or i < 0 for i in self.renewed
        ):
            raise ValueError("expected a frozen set of role indices")


def _size(n: int) -> None:
    if type(n) is not int or n < 1:
        raise ValueError("a cohort needs at least one role")


def peak(n: int, history: tuple[Handoff, ...]) -> int:
    """Exact worst final count. Public histories run oldest to newest."""
    _size(n)
    exposed = set(range(n))
    bound, later_drift = n, 0
    for step in reversed(history):
        if not isinstance(step, Handoff) or any(i >= n for i in step.renewed):
            raise ValueError("handoff outside the cohort")
        exposed.difference_update(step.renewed)
        bound = min(bound, len(exposed) + later_drift)
        later_drift += step.drift
    return min(bound, later_drift)


def guarantees(n: int, quota: int, history: tuple[Handoff, ...]) -> tuple[bool, bool]:
    """Can always honor a refusal, can always deliver requested available care."""
    _size(n)
    if type(quota) is not int or not 1 <= quota <= n:
        raise ValueError("quota outside the cohort")
    risk = peak(n, history)
    return risk < quota, quota <= n - risk


def rotation(n: int, width: int, turns: int) -> tuple[Handoff, ...]:
    """Consecutive blocks on a ring, with one possible new lapse per turnover."""
    _size(n)
    if type(width) is not int or not 0 <= width <= n:
        raise ValueError("invalid renewal width")
    if type(turns) is not int or turns < 0:
        raise ValueError("invalid turn count")
    return tuple(
        Handoff(frozenset((t * width + i) % n for i in range(width)))
        for t in range(turns)
    )
