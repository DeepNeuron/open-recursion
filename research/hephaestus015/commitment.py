"""Search by distinct observations before scoring any downstream task."""

from collections import Counter, defaultdict
import json

WORLDS = range(8)
SLOTS = range(4)
TABLES = range(256)
LABELS = "ABCD"


def truth(fn):
    return sum(fn(w >> 2, (w >> 1) & 1, w & 1) << w for w in WORLDS)


RAW = (truth(lambda x, y, z: x ^ y ^ z), truth(lambda x, y, z: y),
       truth(lambda x, y, z: z), truth(lambda x, y, z: y ^ z))


def designs():
    for i in SLOTS:
        for q in TABLES:
            yield i, q, RAW[:i] + (q,) + RAW[i + 1:]


def record(code, world):
    return sum(((q >> world) & 1) << i for i, q in enumerate(code))


def cells(code, erased=None):
    groups = defaultdict(list)
    mask = 15 if erased is None else 15 ^ (1 << erased)
    for w in WORLDS:
        groups[record(code, w) & mask].append(w)
    return tuple(tuple(g) for g in groups.values())


def counts(code):
    return tuple(len(cells(code, i)) for i in SLOTS)


def optimum(groups, rewards):
    """Total payoff, with the best single action chosen in each observation cell."""
    return sum(max(sum(rewards[w][a] for w in g) for a in range(len(rewards[0])))
               for g in groups)


def prediction(code):
    # For each goal, let nature choose the hardest erasure after the goal is fixed.
    parts = [cells(code, i) for i in SLOTS]
    scores = Counter()
    for q in TABLES:
        rewards = [[int(a == (q >> w) & 1) for a in (0, 1)] for w in WORLDS]
        scores[min(optimum(part, rewards) for part in parts)] += 1
    return dict(sorted(scores.items()))


def hidden_error(code):
    """Return two distinct worlds and a received word one flip from each, if any."""
    seen = {}
    for w in WORLDS:
        for i in SLOTS:
            received = record(code, w) ^ (1 << i)
            if received in seen and seen[received] != w:
                return [seen[received], w, received]
            seen[received] = w
    return None


def report():
    hist = Counter()
    copy_best = 0
    winners = []
    for i, q, code in designs():
        m = min(counts(code))
        hist[m] += 1
        if q in RAW or 255 - q in RAW:
            copy_best = max(copy_best, m)
        if m == 8:
            winners.append((i, q, code))
    if not winners:
        raise ValueError("no robust replacement")
    raw = counts(RAW)
    return {
        "raw": RAW, "raw_cells_by_erasure": raw, "raw_without_loss": len(cells(RAW)),
        "replacement_histogram_by_min_cells": dict(sorted(hist.items())),
        "best_copy_or_inversion": copy_best,
        "winners": [{"replace": LABELS[i], "table": q, "error_collision": hidden_error(code)}
                    for i, q, code in winners],
        "binary_goals_by_worst_correct": {
            "raw": prediction(RAW), "first_winner": prediction(winners[0][2])},
        "break_even_fee_in_eighths": 8 - min(raw),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
