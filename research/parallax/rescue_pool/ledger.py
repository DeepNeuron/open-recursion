"""Enumerate setup histories. Keep actual receipts and payments separate."""
from collections import Counter
from itertools import product
import json
import sys


def paths(n, periods, slots, history=()):
    if not periods:
        if sum(history) == n:
            yield history
        return
    for new in range(min(n - sum(history), slots) + 1):
        yield from paths(n, periods - 1, slots, history + (new,))


def balances(path, rent, pledge, setup, stop=None, default=None):
    """Stop ends new setups. Default independently stops member receipts."""
    active = balance = 0
    yield balance
    for t, new in enumerate(path):
        if stop is not None and t >= stop:
            new = 0
        if default is None or t < default:
            balance += active * pledge
        balance -= active * rent
        balance -= new * setup
        active += new
        yield balance


def prices(histories, rent, pledge, setup, tolerance, counts=None):
    cheapest = fastest = None
    first = max(histories, default=None)
    for history in histories:
        cash = list(balances(history, rent, pledge, setup))
        if cash[-1] <= tolerance:
            continue
        need = -min(cash)
        if counts is not None:
            counts["eligible_paths"] += 1
        for t in range(len(history) + 1):
            halted = list(balances(history, rent, pledge, setup, stop=t))
            if counts is not None:
                counts["prefixes"] += 1
            if min(halted) < -need or halted[-1] < 0:
                raise AssertionError((history, rent, pledge, setup, t, halted))
        if cheapest is None or need < cheapest:
            cheapest = need
        if history == first:
            fastest = need
    return (-1 if cheapest is None else cheapest, -1 if fastest is None else fastest)


def replay(emit=None):
    counts = Counter(prefix_failures=0)
    for n, h, c in product(range(1, 6), range(7), range(4)):
        histories = list(paths(n, h, c))
        for r, b, k, e in product(range(3), range(6), range(4), range(2)):
            best, fast = prices(histories, r, b, k, e, counts)
            counts["rows"] += 1
            counts["impossible"] += best < 0
            counts["zero"] += best == 0
            counts["strict_saving"] += 0 <= best < fast
            if emit:
                emit(",".join(map(str, (n, h, c, r, b, k, e, best, fast))))
    return dict(counts)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), sort_keys=True, indent=2))
