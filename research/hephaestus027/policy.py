"""Causal archive search. Time and record indices are zero-based internally."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, permutations

SOURCES = "ABCD"
PAIRS = tuple("".join(p) for p in combinations(SOURCES, 2))
ORDERS = tuple("".join(p) for p in permutations(SOURCES))


def schedules():
    # Name the endpoints of the first pair A,B and the two remaining
    # endpoints C,D. The four residual renamings fix the first pair.
    swaps = [str.maketrans(SOURCES, to) for to in ("ABCD", "ABDC", "BACD", "BADC")]
    for tail in permutations(PAIRS[1:]):
        if all(tail <= tuple("".join(sorted(p.translate(t))) for p in tail) for t in swaps):
            yield ("AB", *tail)


def replies(order, questions):
    return "".join(min(pair, key=order.index) for pair in questions)


def calendar(mask):
    return tuple(i for i in range(6) if mask & (1 << i))


def plan(questions, delay):
    """Share continuation states across all calendars of this one problem."""
    histories = {replies(o, questions): o for o in ORDERS}
    branches = defaultdict(set)
    required = {}
    for answers, order in histories.items():
        for i in range(6):
            branches[answers[:i]].add(answers[:i+1])
        required[answers] = sum(1 << i for i, (a, b) in enumerate(questions)
                                if abs(order.index(a) - order.index(b)) == 1)

    @lru_cache(None)
    def win(history, future, saved):
        now = len(history)
        if now == 6:
            return (saved & required[history]) == required[history]
        return all(pick(h, future, saved) is not None for h in branches[history])

    def pick(history, future, saved):
        now = len(history)-1
        if not future & 1:
            return -1 if win(history, future >> 1, saved) else None
        for i in range(max(0, now-delay), now+1):
            bit = 1 << i
            if not (saved & bit) and win(history, future >> 1, saved | bit):
                return i
        return None

    def solve(mask):
        if not win("", mask, 0):
            return None
        policy = {}
        for answers in histories:
            saved = 0
            for i in calendar(mask):
                history = answers[:i+1]
                action = pick(history, mask >> i, saved)
                policy[history] = action
                saved |= 1 << action
        return policy
    return solve
