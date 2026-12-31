"""Exploratory. One precommitted run, assuming input-independent sharing."""
from .probes import _check, vote


def guarded(duplicates, pairs):
    """Up to 13 duplicate pairs then exactly 59 distinct pairs.

    Each duplicate row is (x,z,a,b), each distinct row (x,z,a,b,die).
    Supply independent uniform challenges with replacement across trials,
    condition on the stated equality or inequality within each trial.
    None means withhold. Do not rerun until the guard passes.
    """
    count = 0
    for x, z, a, b in duplicates:
        _check((x, z, a, b))
        count += 1
        if count > 13 or x != z:
            raise ValueError("expected 13 duplicate challenges")
        if a != b:
            return None
    if count != 13:
        raise ValueError("incomplete guard")
    total = 0
    count = 0
    for row in pairs:
        count += 1
        if count > 59:
            raise ValueError("too many vote pairs")
        total += vote(*row)
    if count != 59:
        raise ValueError("incomplete vote sample")
    return 'global' if total >= 35 else 'partial'
