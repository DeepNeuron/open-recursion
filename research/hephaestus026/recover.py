"""Recover a five-occasion response from all 31 exposed terminal counts."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path
import json


class Inconsistent(ValueError):
    """No fitting two-occasion model within the three-record allowance."""


BITS = (1, 2, 4, 8, 16)
PAIRS = list(combinations(BITS, 2))


def majority(values):
    values = sorted(values)
    candidate = values[len(values)//2]
    if 2*values.count(candidate) <= len(values):
        raise Inconsistent("no strict majority")
    return candidate


def scalar(x):
    # x[0] is absent. Never use a contrast through that vertex.
    pair = {}
    for i, j in PAIRS:
        pair[i | j] = majority(x[s | i | j] - x[s | i] - x[s | j] + x[s]
                               for s in range(1, 32) if not s & (i | j))
    adjusted = {s: x[s]-sum(v for p, v in pair.items() if s & p == p) for s in x}
    main = {i: majority(adjusted[s | i] - adjusted[s]
                        for s in range(1, 32) if not s & i) for i in BITS}
    base = majority(adjusted[s]-sum(v for i, v in main.items() if s & i) for s in x)
    terms = {**main, **pair}
    return tuple(base + sum(v for m, v in terms.items() if m & s == m)
                 for s in range(32))


def valid(row):
    return (isinstance(row, (list, tuple)) and len(row) == 4 and
            all(type(x) is int and x >= 0 for x in row) and sum(row) == 256)


def moves(a, b):
    """Minimum requests redirected to turn one equal-budget allocation into another."""
    return sum(max(x-y, 0) for x, y in zip(a, b, strict=True))


def unavoidable(rows, budget):
    """Minimum number of exposed outcomes different from an unknown quiet one."""
    match, count = Counter(map(tuple, rows)).most_common(1)[0]
    return match, max(0, len(rows)-count-budget)


def validate(rows):
    if not isinstance(rows, (list, tuple)) or len(rows) != 31 or not all(map(valid, rows)):
        raise ValueError("need 31 allocations of 256 nonnegative integer requests")


def decode(rows):
    """Rows in numerical mask order 1 through 31. The archive keys are trusted."""
    validate(rows)
    columns = [scalar(dict(enumerate(col, 1))) for col in zip(*rows)]
    fitted = list(zip(*columns))
    bad = [i for i, row in enumerate(rows, 1) if tuple(row) != fitted[i]]
    if len(bad) > 3 or not all(map(valid, fitted)):
        raise Inconsistent("joint record or allocation check failed")
    return fitted, bad


def order(x):
    return tuple((x[i] > x[j]) - (x[i] < x[j]) for i, j in combinations(range(4), 2))


def describe(start, quiet, full):
    def delta(x, y):
        return tuple(a-b for a, b in zip(x, y))
    return dict(start=start, never=quiet, always=full,
                natural=delta(quiet, start), exposure=delta(full, quiet),
                observed=delta(full, start),
                natural_order_change=order(quiet) != order(start),
                exposure_order_change=order(quiet) != order(full))


def diagnose(start, rows):
    if not valid(start):
        raise ValueError("invalid starting allocation")
    validate(rows)
    _, minimum = unavoidable(rows, 3)
    result = dict(minimum_changed_schedules=minimum)
    try:
        fitted, bad = decode(rows)
    except Inconsistent as issue:
        return dict(**result, pair_model=None, reason=str(issue))
    q, full = fitted[0], fitted[-1]
    return dict(**result, pair_model=dict(**describe(start, q, full), mismatched_masks=bad),
                persistent_shift_sensitivity=dict(to_erase_natural=moves(q, start),
                                                  to_erase_exposure=moves(q, full)))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="JSON array of rows or lock.json")
    parser.add_argument("--start", type=int, nargs=4, default=[70, 66, 62, 58])
    args = parser.parse_args()
    try:
        data = json.loads(args.archive.read_text())
        rows = data["first"] if isinstance(data, dict) else data
        print(json.dumps(diagnose(args.start, rows), indent=2))
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
