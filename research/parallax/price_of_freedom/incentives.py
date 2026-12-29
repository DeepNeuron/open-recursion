"""Independent finite search using actual payments and net revenue."""
from itertools import product
from collections import Counter
import json
import sys


def guarantees(outcomes, epsilon):
    """Pairs of (payoff, successful). Adversarial choice within epsilon."""
    top = max(value for value, _ in outcomes)
    return all(ok or value < top - epsilon for value, ok in outcomes)


def menu(losses, labels, mask, cap, epsilon):
    for payment in product(range(cap + 1), repeat=3):
        outcomes = [(payment[label] - loss, bool(mask & (1 << i)))
                    for i, (label, loss) in enumerate(zip(labels, losses, strict=True))]
        if guarantees(outcomes, epsilon):
            return True
    return False


def schedules(n, h, c, prefix=(0,)):
    if len(prefix) == h + 1:
        yield prefix
        return
    for extra in range(min(c, n - prefix[-1]) + 1):
        yield from schedules(n, h, c, prefix + (prefix[-1] + extra,))


def net(path, n, rent, cost):
    return sum(rent * (n - before) - cost * (after - before)
               for before, after in zip(path, path[1:]))


def prices(n, h, c, rent, cost, epsilon):
    paths = list(schedules(n, h, c))
    complete = [p for p in paths if p[-1] == n]
    if not complete:
        return (-1, -1, -1)
    first = max(complete)  # Lexicographically greatest actual trajectory.
    earnings = {p: net(p, n, rent, cost) for p in paths}

    def search(goal, signal):
        # Give the target label the cap and rivals zero. This is the
        # most favorable vector for that label, even with many labels.
        rows = [(v, goal(p), signal(p)) for p, v in earnings.items()]
        # A larger prize cannot improve any comparison within a label.
        limit = max(earnings.values()) - min(earnings.values()) + epsilon + 1
        for prize in range(limit + 1):
            if guarantees([(v + prize * seen, ok) for v, ok, seen in rows], epsilon):
                return prize
        return -1

    def done(p):
        return p[-1] == n

    def prompt(p):
        return p == first

    return search(done, done), search(prompt, prompt), search(prompt, done)


def replay(emit=None):
    counts = Counter()
    triples = list(product(range(3), repeat=3))
    for i, losses in enumerate(triples):
        for j, labels in enumerate(triples):
            for mask, cap, eps in product(range(8), range(5), range(2)):
                ok = menu(losses, labels, mask, cap, eps)
                counts["menus"] += 1
                counts["implementable"] += ok
                if emit:
                    emit(f"M,{i},{j},{mask},{cap},{eps},{int(ok)}")
    for args in product(range(1, 6), range(6), range(4), range(4), range(4), range(3)):
        deadline, prompt, terminal = prices(*args)
        counts["bridges"] += 1
        counts["unreachable"] += deadline < 0
        counts["timing_needed"] += terminal < 0 <= prompt
        counts["prompt_costlier"] += prompt > deadline
        if emit:
            emit(",".join(map(str, ("B", *args, deadline, prompt, terminal))))
    return dict(counts)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), indent=2, sort_keys=True))
