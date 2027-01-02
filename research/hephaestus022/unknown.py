"""Exact finite experiments for PRE-9422. No sampling or external calls."""
from collections import Counter
from itertools import product
import json

# Every row has denominator 16. Indices are 00, 01, 10, 11.
OLD = ((9, 3, 3, 1), (4, 4, 4, 4), (1, 3, 3, 9))
NEW = (5, 3, 3, 5)
HORIZONS = (16, 64, 256)
# A score is eight times a nonnegative payoff multiplier.
PAYOFFS = ((8, 12, 4, 8), (8, 4, 12, 8), (2, 12, 12, 6),
           (11, 3, 3, 11), (6, 12, 12, 2))


def weights(row):
    a, b, c, d = row
    return 3*a + d - 2*(b+c), 5*(b+c) - 3*(a+d), a + 3*d - 2*(b+c)


def scores(row):
    return tuple(sum(x * (f-8) for x, f in zip(row, payoff)) for payoff in PAYOFFS)


def compositions(n, parts):
    if parts == 1:
        yield (n,)
        return
    for x in range(n + 1):
        for tail in compositions(n - x, parts - 1):
            yield (x,) + tail


def mixtures(n):
    # Forward generation, using no inverse formula or payoff test.
    answer = {}
    for w in compositions(n, 3):
        raw = tuple(sum(i*j for i, j in zip(w, col)) for col in zip(*OLD))
        if all(x % 16 == 0 for x in raw):
            answer[tuple(x//16 for x in raw)] = w
    return answer


def grid(n):
    oracle = mixtures(n)
    failures = []
    counters = Counter()
    for row in compositions(n, 4):
        a, b, c, d = row
        w = weights(row)
        belongs = b == c and min(w) >= 0
        separated = max(scores(row)) > 0
        if belongs != (row in oracle) or separated == belongs:
            failures.append(row)
        if belongs:
            pure = max(w) == n
            if oracle.get(row) != w or (a*d > b*c) != (not pure):
                failures.append(row)
            counters["pure" if pure else "mixed"] += 1
        else:
            counters["separated"] += 1
    return {"counts": dict(counters), "mismatches": failures}


def change(i, j):
    """Log base two of the order bet, for two pair indices."""
    if i.bit_count() + j.bit_count() != 2:
        return 0
    return 1 if i in (0, 3) else -1


def block(row):
    return tuple(sum(row[i]*row[j] for i, j in product(range(4), repeat=2)
                     if change(i, j) == step) for step in (-1, 0, 1))


def count_law(row):
    return tuple(sum(row[i]*row[j] for i, j in product(range(4), repeat=2)
                     if i.bit_count() + j.bit_count() == n) for n in range(5))


def crossing(rows, horizon, barrier=4):
    """Backward recursion. The maximizer can choose anew at every node."""
    if horizon < 0 or barrier <= 0:
        raise ValueError("nonnegative horizon and positive barrier required")
    kernels = tuple(map(block, rows))
    # State is remaining distance to threshold. Gaps > remaining time
    # contribute zero. At gap zero every continuation already won.
    values = [1]
    for _ in range(horizon):
        padded = values + [0, 0]
        values = [256 * values[0]] + [
            max(loss*padded[d+1] + flat*padded[d] + win*padded[d-1]
                for loss, flat, win in kernels)
            for d in range(1, len(values)+1)
        ]
    return (values[barrier] if barrier <= horizon else 0), 256**horizon


def brute(rows, horizon, capital=0, barrier=4):
    """Full history tree. No kernel aggregation or memoized gap state."""
    if capital >= barrier:
        return 256**horizon
    if not horizon:
        return 0
    leaves = {}
    for i, j in product(range(4), repeat=2):
        word = f"{i:02b}{j:02b}"
        step = 0
        if word.count("1") == 2:
            step = 1 if word in ("0011", "1100") else -1
        leaves[i, j] = brute(rows, horizon-1, capital+step, barrier)
    return max(sum(row[i]*row[j]*value for (i, j), value in leaves.items())
               for row in rows)


def selection(n=10):
    # On informative blocks exactly one of three pairings wins.
    # Conditional on two ones the winner is uniform under a held setting.
    single = any_hit = 0
    for winners in product(range(3), repeat=n):
        level = [0, 0, 0]
        peaks = [0, 0, 0]
        for win in winners:
            for i in range(3):
                level[i] += 1 if i == win else -1
                peaks[i] = max(peaks[i], level[i])
        single += peaks[0] >= 4
        any_hit += max(peaks) >= 4
    return dict(preselected=single, selected_after=any_hit, paths=3**n)


def report():
    result = {"grid": {n: grid(n) for n in (16, 32, 64)},
              "post_selection": selection(), "models": {}}
    for label, rows in (("adaptive_old", OLD), ("iid_pairs", (NEW,))):
        checks = []
        for n in range(5):
            for barrier in (1, 2, 3, 4):
                exact, _ = crossing(rows, n, barrier)
                if exact != brute(rows, n, barrier=barrier):
                    checks.append((n, barrier))
        result["models"][label] = {
            "loss_hold_win": [block(row) for row in rows],
            "count_laws": [count_law(row) for row in rows],
            "brute_mismatches": checks,
            "crossings": {n: crossing(rows, n) for n in HORIZONS}}
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
