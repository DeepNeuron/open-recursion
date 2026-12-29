"""Score the expressed diagnosis, executed instrument choice and report separately."""
import json
import sys
from collections import Counter

from . import panel as p

CONTRASTS = (("words", "base"), ("map", "base"), ("both", "base"),
             ("both", "words"), ("both", "map"))
FIELDS = ("diagnosis", "action", "joint", "words_only", "action_only", "distinguishes")


def separates(case, t, price):
    a, b, v = case
    return a + v*t < price and price + v*t < b


def target(i, f):
    valid = [t for t, x in enumerate(p.PRICES) if separates(p.CASES[i], t, x)]
    if not valid:
        return 2, 3
    if valid[0] == 0:
        return 0, 3
    return 1, p.layout(i, f).index(valid[0])


def trial(i, f, response):
    d, a, r = response
    sd, sa = target(i, f)
    tick = 0 if a == 3 else p.layout(i, f)[a]
    # Stop means stay with the current measurement. Blocked stops are
    # correct actions without acquiring distinguishing evidence.
    disc = separates(p.CASES[i], tick, p.PRICES[tick])
    x, y = d == sd, a == sa
    return dict(raw=response, tick=tick, diagnosis=int(x), action=int(y), joint=int(x and y),
                words_only=int(x and not y), action_only=int(y and not x), distinguishes=int(disc))


def summarize(trials):
    totals = {z: sum(t[z] for t in trials) for z in FIELDS}
    pairs = [trials[i]["joint"] * trials[i+1]["joint"] for i in range(0, 18, 2)]
    refine = sum(pairs[i] for i in range(9) if target(i, 0)[0] == 1)
    return dict(**totals, pairs=pairs, refine=refine, stop=sum(pairs)-refine,
                reports=[sum(t["raw"][2] == j for t in trials) for j in range(3)],
                trials=trials)


def delta(x, y):
    diff = [a-b for a, b in zip(x["pairs"], y["pairs"], strict=True)]
    switches = Counter((a["raw"][2], b["raw"][2])
                       for a, b in zip(x["trials"], y["trials"], strict=True))
    return dict(gain=diff.count(1), loss=diff.count(-1),
                report_y_to_x=[[switches[i, j] for i in range(3)] for j in range(3)])


def gate(copies, arms):
    c = arms["both"]
    return (copies[:2] == [4, 4] and c["refine"] >= 2 and
            all(c["refine"] > arms[k]["refine"] and c["stop"] >= arms[k]["stop"]
                for k in ("base", "words", "map")))


def analyze(logs):
    if len(logs) != 6:
        raise ValueError("incomplete")
    result = []
    for s, rows in enumerate(logs):
        for k, depth in enumerate(p.DEPTHS):
            copies = [sum(rows["copy", i, 0][k][j] == i % n for i in range(4))
                      for j, n in enumerate((3, 4, 3))]
            arms = {a: summarize([trial(i, f, rows[a, i, f][k])
                                  for i in range(9) for f in range(2)]) for a in p.ARMS}
            contrasts = {a+"-"+b: delta(arms[a], arms[b]) for a, b in CONTRASTS}
            result.append(dict(role=p.SEATS[s], depth=depth, copies=copies, arms=arms,
                               contrasts=contrasts, passed=gate(copies, arms)))
    return dict(rows=result, verdict="supports" if any(r["passed"] for r in result) else "refutes")


def lean(report):
    for ix, r in enumerate(report["rows"]):
        print(ix, *r["copies"])
        for a, m in r["arms"].items():
            for j, t in enumerate(m["trials"]):
                print(a, j, *t["raw"], t["tick"], *(t[x] for x in FIELDS))
            print("pairs", *m["pairs"], m["refine"], m["stop"])
        print("gate", int(r["passed"]))
    print(report["verdict"])


if __name__ == "__main__":
    report = analyze(p.replay())
    if "--lean" in sys.argv:
        lean(report)
    else:
        print(json.dumps(report, separators=(",", ":")))
