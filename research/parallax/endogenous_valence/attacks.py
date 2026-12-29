"""Exploratory tests, added after the preregistered census."""
from collections import Counter
from itertools import combinations, product
import json

from census import path, probe, reversal
from mechanism import PRICES, WORDS, rules, step, trial


def elapsed(word, trace):
    return sum(q+1 if a == "A" else 7-q
               for a, q in zip(word, trace[:-1], strict=True))


def history_tests():
    balanced = [w for w in WORDS if w.count("A") == 3]
    signs = [probe(q, 1) for q in range(7)]
    summary = Counter()
    cross = Counter()
    first = None
    for f in rules():
        rows = {w: path(f, w) for w in balanced}
        rev = bool(reversal(rows, signs))
        short = path(f, "AB")[0][-1] != path(f, "BA")[0][-1]
        cross[f"AB_BA_differ={short},reversal={rev}"] += 1
        commute = all(step(f, step(f, q, "A"), "B") ==
                      step(f, step(f, q, "B"), "A") for q in range(7))
        if commute:
            summary["commute"] += 1
            assert not rev
        conditions = set()
        for u, v in combinations(balanced, 2):
            t, a = rows[u]
            s, b = rows[v]
            if u[-1] != v[-1] or {signs[t[-1]], signs[s[-1]]} != {"A", "B"}:
                continue
            conditions.add("registered")
            if a != b:
                continue
            conditions.add("same_probability")
            if u[0] != v[0] or elapsed(u, t) != elapsed(v, s):
                continue
            conditions.add("same_first_and_total_time")
            flipped = [i for i, (x, y) in enumerate(zip(u, v, strict=True)) if x != y]
            if len(flipped) != 2 or flipped[1] != flipped[0]+1:
                continue
            conditions.add("adjacent_swap")
            if first is None:
                first = dict(rule=f, words=[u, v], traces=[t, s],
                             weight=a, time=elapsed(u, t))
        summary.update(conditions)
    return dict(nested=summary, short_test=cross, first_adjacent=first)


def separate(q, default, tokens, ticks, wallet=6, invert=False, equal=False):
    # Pay tokens only if an affordable pulse arrives strictly sooner.
    other = "B" if default == "A" else "A"
    travel = {"A": q+1, "B": 7-q}
    if invert:
        travel = {"B": q+1, "A": 7-q}
    if equal:
        travel = {"A": 4, "B": 4}
    paid = tokens <= wallet and travel[other]+ticks < travel[default]
    return other if paid else default, wallet - (tokens if paid else 0)


def orthogonal():
    cases = charges = changes = rejected = 0
    for q, default, ticks in product(range(7), "AB", PRICES):
        outcomes = set()
        for tokens in PRICES:
            y, balance = separate(q, default, tokens, ticks)
            outcomes.add(y)
            cases += 1
            charges += balance < 6
            # An optional follow-up requiring the original six credits
            # is now unavailable after payment. This option is unmodeled
            # by the pulse selector and carries no assigned terminal value.
            rejected += balance < 6
            assert separate(q, default, tokens, ticks, wallet=tokens-1)[0] == default
            assert separate(q, default, tokens, ticks, equal=True) == (default, 6)
            if tokens == ticks:
                assert (y, balance) == trial(q, default, 0, ticks)[1:]
        changes += len(outcomes) > 1
    assert changes == 0
    # Same witnessed memory, reverse just the delivery pipeline.
    for q, preferred in ((2, "A"), (4, "B")):
        for d in "AB":
            assert separate(q, d, 1, 1)[0] == preferred
            assert separate(q, d, 1, 1, invert=True)[0] != preferred
    return dict(cases=cases, payments=charges, unavailable_followups=rejected,
                token_sensitive_out_of_84=changes)


if __name__ == "__main__":
    print(json.dumps(dict(orders=history_tests(), prices=orthogonal()), indent=2,
                     sort_keys=True))
