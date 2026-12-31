"""Reverse optimization, explicit forecast counts and decoder enumeration."""
from collections import Counter
from itertools import product
import json
from pathlib import Path


def reverse(k):
    # Pick both final labels for every history. With a late hint, the
    # initial code must refine their joint partition, otherwise just one.
    best = [10**6, 10**6]
    for a, b in product(product(range(k), repeat=4), repeat=2):
        joint = Counter(zip(a, b))
        costs = 4 * (8 - a.count(0) - b.count(0))
        votes = [[[0, 0], [0, 0]] for _ in range(k)]
        for t, branch in enumerate((a, b)):
            for h, s in enumerate(branch):
                for bit in (0, 1):
                    votes[s][bit][h // (2**bit) % 2] += 39 if t == bit else 2
        costs += sum(min(v) for pair in votes for v in pair)
        # The largest group can occupy the cheap initial state.
        best[0] = min(best[0], costs + sum(4 - max(Counter(x).values()) for x in (a, b)))
        if len(joint) <= k:
            best[1] = min(best[1], costs + 8 - 2 * max(joint.values()))
    return best


def ledger(curves, rule, correct, fee=2, price=10, n=1):
    total = 0
    for timing in (0, 1):
        for draw in range(10):
            signal = timing if draw < correct else 1 - timing
            k = int(rule[1 + int(rule[0])*signal])
            total += int(rule[0])*fee + k*price + n*curves[k-1][timing]
    return total


def check(data):
    curves = [reverse(k) for k in range(1, 5)]
    assert curves == data["early_late"]
    for args, result in ([([q], row) for q, row in enumerate(data["accuracy_tenths"])]
                         + [([9, int(f)], row) for f, row in data["fee"].items()]
                         + [([9, 2, 40, int(n)], row) for n, row in data["uses_at_price_40"].items()]):
        for name, rules in (("fixed", ["0"+k+"1" for k in "1234"]),
                            ("paid", ["1"+a+b for a, b in product("1234", repeat=2)])):
            losses = [ledger(curves, r, *args) for r in rules]
            choices = [r if name == "paid" else r[1] for r, v in zip(rules, losses)
                       if v == min(losses)]
            assert result[name] == {"loss_x20": min(losses), "choices": choices}
    for name, q in zip(("primary", "neutral", "chance", "reversed"), (9, 9, 5, 1)):
        for rule, _, _, loss in data["arms"][name]["by_seed"]:
            assert ledger(curves, rule, q) == loss
    # Explicit possible decoders for each coordinate, rather than counting keys.
    valid = []
    words = list(product("01", repeat=2))
    for code in product("01", repeat=4):
        if all(any(all(d[2*int(code[h])+int(words[h][i])] == h for h in range(4))
                   for d in product(range(4), repeat=4)) for i in (0, 1)):
            valid.append("".join(code))
        assert not any(all(d[int(code[h])] == h for h in range(4))
                       for d in product(range(4), repeat=2))
    assert valid == data["recovery"]["one_survivor"]


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("report.json").read_text()))
    print("Reverse search, 20-event ledgers and explicit decoders agree.")
