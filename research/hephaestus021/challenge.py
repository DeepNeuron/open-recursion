"""Exploratory relaxation of the one-error premise, after PRE-9421."""
from collections import Counter
import json

from .closure import WORLDS, accurate, assumption, cells, distance, signals, verdict


def challenge():
    # Hold the reading fixed, but challenge every one-error explanation
    # with all worlds that could have produced it using two wrong values.
    rows = Counter()
    panel = {w: signals(w)[:7] for w in WORLDS}
    for r in cells(7):
        observed = {w: distance(code, r) for w, code in panel.items()}
        wider = [w for w, n in observed.items() if n <= 2]
        bounded = all(observed[w] <= 1 for w in wider)
        rows[bounded, verdict(wider, assumption), verdict(wider, accurate)] += 1
    return [dict(at_most_one_certified=b, A=a, Q=q, reports=n)
            for (b, a, q), n in sorted(rows.items())]


if __name__ == "__main__":
    print(json.dumps(challenge(), indent=2, sort_keys=True))
