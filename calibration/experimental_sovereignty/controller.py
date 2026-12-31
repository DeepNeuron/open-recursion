"""Two feedback policies for a stable, target-separating state sensor.

A command may overwrite an already correct state. Reads do not change it.
The receipt is deliberately ignored. Bounds are per run, not per retry.
"""

from collections.abc import Callable

Issue = Callable[[], object]
Read = Callable[[], bool]


def _check(d: int, r: int) -> None:
    if type(d) is not int or type(r) is not int:
        raise TypeError("budgets must be integers")
    if min(d, r) < 0:
        raise ValueError("negative fault budget")


def _sample(read: Read) -> bool:
    value = read()
    if type(value) is not bool:
        raise TypeError("missing or non-Boolean observation")
    return value


def fast(issue: Issue, read: Read, d: int, r: int) -> None:
    """Minimize worst-case writes plus reads. Return only at a certified state."""
    _check(d, r)
    issue()
    if d == 0:
        return
    remaining, lead = d + r, 0
    while remaining:
        if _sample(read):
            remaining -= 1
            lead += 1
        elif lead:
            lead -= 1
        else:
            # The epoch ended with one more no than yes. Whether it was
            # a bad write or a good write, at least #no faults were spent.
            remaining -= 1
            issue()


def scarce(issue: Issue, read: Read, d: int, r: int) -> None:
    """Minimize worst-case actions subject to at most d+1 writes."""
    _check(d, r)
    for _ in range(d):
        issue()
        yes = no = 0
        while yes <= r and no <= r:
            if _sample(read):
                yes += 1
            else:
                no += 1
        if yes > r:
            return
    # Every prior write was proved bad. No delivery fault is left.
    issue()
