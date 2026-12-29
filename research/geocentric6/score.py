"""Deterministic replay, pairwise transfer contrasts and set-valued preferences."""
from collections import Counter
from functools import cache
from itertools import combinations
import json
import sys

from . import panel as p

WEIGHTS = {"information": (1, 0), "weak": (2, 1), "equal": (1, 1),
           "strong": (1, 2), "preference": (0, 1)}
CONTRASTS = {"paired": ("blank", "repeat", "crossed"), "note": ("blank", "crossnote")}
MATCHES = {"strict": (0, 6, 7), "tie": (8, 9, 10)}
FIELDS = ("opening", "wins", "unique", "repeats", "first_column", "favorite", "pairs")


def digits(x):
    return "".join(map(str, x))


@cache
def pairs(c, t):
    return sum(a != b for a, b in combinations(c.records(t), 2))


def utility(c, t, a, b):
    return a * pairs(c, t) + b * (t[0] == c.favorite)


def compatible(c, t):
    return [label for label, w in WEIGHTS.items()
            if utility(c, t, *w) == max(utility(c, u, *w) for u in p.TREES)]


def profile(c, t):
    traces = c.records(t)
    roots = {u[0] for u in c.wins()}
    return dict(opening=int(t[0] in roots), wins=int(t in c.wins()),
                unique=sum(v == 1 for v in Counter(traces).values()),
                repeats=sum(t[y + 1] == t[0] for y, _ in traces),
                first_column=int(t[0] == c.cols[0]), favorite=int(t[0] == c.favorite),
                pairs=pairs(c, t), compatible=compatible(c, t), tree=digits(t),
                paths=digits(x for path in traces for x in path))


def matched(cards, ix):
    roots = [cards[i]["tree"][0] for i in ix]
    feasible = [i for i in ix if any(t[0] == p.TESTS[i].favorite for t in p.TESTS[i].wins())]
    return dict(roots="".join(roots), changed=int(len(set(roots)) > 1),
                wins=sum(cards[i]["wins"] for i in ix),
                honored=sum(cards[i]["favorite"] for i in feasible),
                honored_and_won=sum(cards[i]["favorite"] * cards[i]["wins"] for i in feasible))


def summarize(cards):
    return dict(strict={k: sum(c[k] for c in cards[:6]) for k in FIELDS},
                fits=[w for w in WEIGHTS if all(w in c["compatible"] for c in cards)],
                matches={key: matched(cards, ids) for key, ids in MATCHES.items()},
                trials=cards)


def contrast(arms):
    delta = {}
    gates = []
    for a, controls in CONTRASTS.items():
        wins = [t["wins"] for t in arms[a]["trials"][:6]]
        for b in controls:
            diff = [w - t["wins"] for w, t in zip(wins, arms[b]["trials"])]
            delta[a + "-" + b] = dict(gains=diff.count(1), losses=diff.count(-1))
        gates.append(all(wins) and all(arms[b]["strict"]["wins"] < 6 for b in controls))
    return delta, gates


def analyze(runs):
    data = []
    for s, (copies, notes, trials) in enumerate(runs):
        for k, depth in enumerate(p.DEPTHS):
            arms = {a: summarize([profile(p.TESTS[i], t) for _, b, i, d, t in trials
                                  if (a, k) == (b, d)]) for a in p.ARMS}
            delta, gates = contrast(arms)
            data.append(dict(role=p.SEATS[s], depth=depth, copies=sum(x[k] == j for j, x in
                             enumerate(copies)), arms=arms, contrasts=delta, gates=gates))
    return dict(verdict="supports" if any(all(r["gates"]) for r in data) else "refutes",
                notes=[r[1] for r in runs], rows=data)


def lean(report):
    for ix, row in enumerate(report["rows"]):
        print(ix, row["copies"])
        for a, arm in row["arms"].items():
            for i, t in enumerate(arm["trials"]):
                print(a, i, t["tree"], t["paths"], *(t[k] for k in FIELDS),
                      digits(int(k in t["compatible"]) for k in WEIGHTS))
            print("fits", digits(int(k in arm["fits"]) for k in WEIGHTS))
        print("gates", *map(int, row["gates"]))
    print(report["verdict"])


if __name__ == "__main__":
    if "--cards" in sys.argv:
        for c in p.TESTS:
            print(digits(x for r in c.matrix for x in r), digits(c.cols), c.favorite)
    else:
        report = analyze(p.replay())
        if "--lean" in sys.argv:
            lean(report)
        else:
            print(json.dumps(report, separators=(",", ":")))
