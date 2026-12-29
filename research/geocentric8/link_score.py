"""Score both calibrations and the unanchored control on the same observed pair."""
from collections import Counter
import json
import sys

from . import convention as c, panel as p


def goal(i, f):
    if f == 2:
        return 2, 3
    known = i in ((0, 3) if f == 0 else (1, 2))
    return (0, 0) if known else (1, 2)


def arm(results, name, k):
    trials = []
    for i in range(4):
        for f in range(3):
            d, a, r = results[name, i, f][k]
            x, y = goal(i, f)
            trials.append([d, a, r, int(d == x), int(a == y), int((d, a) == (x, y))])
    reversals = [trials[j][5]*trials[j+1][5] for j in range(0, 12, 3)]
    return dict(trials=trials, flips=reversals, paired=sum(reversals),
                stop=sum(t[5] for t in trials[2::3]),
                scores=[sum(t[j] for t in trials) for j in range(3, 6)],
                reports=[sum(t[2] == j for t in trials) for j in range(3)])


def analyze(directory=p.HERE / "engineering"):
    rows = []
    for s in range(6):
        obs = c.load(directory, s)
        for k, depth in enumerate(p.DEPTHS):
            copies = [sum(obs["copy", i, 0][k][j] == i % len(v) for i in range(4))
                      for j, v in enumerate(c.VOCAB)]
            a, b = [arm(obs, name, k) for name in c.ARMS]
            changes = Counter("".join(ch for j, ch in enumerate("DAR") if x[j] != y[j]) or "same"
                              for x, y in zip(a["trials"], b["trials"], strict=True))
            rows.append(dict(role=p.SEATS[s], depth=depth, copies=copies, pairs=a, relation=b,
                             changes=changes))
    return dict(rows=rows, scope="descriptive engineering run")


def lean(data):
    for n, row in enumerate(data["rows"]):
        print(n, *row["copies"])
        for name in c.ARMS:
            a = row[name]
            for j, trial in enumerate(a["trials"]):
                print(name, j, *trial)
            print("paired", *a["flips"], a["paired"], a["stop"])


def table(data):
    print("| Role and readout | Copies | Pairs | Relation |")
    print("| --- | ---: | ---: | ---: |")
    for r in data["rows"]:
        counts = [f'{r[a]["paired"]} + {r[a]["stop"]}' for a in c.ARMS]
        print("|", r["role"], r["depth"], "|", "/".join(map(str, r["copies"])), "|",
              " | ".join(counts), "|")


def check_counts(data):
    """Cross-check the descriptive statements in the accompanying note."""
    rows = data["rows"]
    for name, depth, counts in (
        ("pairs", "plain", [22, 23, 9, 31, 0, 41]),
        ("relation", "plain", [26, 23, 10, 36, 0, 36]),
        ("pairs", "four", [21, 21, 1, 15, 0, 57]),
        ("relation", "four", [25, 17, 4, 25, 0, 47]),
    ):
        group = [r[name] for r in rows if r["depth"] == depth]
        assert list(map(sum, zip(*(m["scores"] + m["reports"] for m in group)))) == counts
        assert all(m["paired"] == 0 for m in group)
    changes = sum((r["changes"] for r in rows), Counter())
    assert changes["R"] == changes["A"] == 21
    matches = [(x, y) for r in rows for x, y in zip(r["pairs"]["trials"],
                                                   r["relation"]["trials"], strict=True)]
    assert Counter((x[2], y[2]) for x, y in matches if x[2] != y[2]) == {(2, 0): 26, (0, 2): 11}
    assert Counter(y[5] - x[5] for x, y in matches) == {1: 6, -1: 2, 0: 136}
    ready = [r for r in rows if r["copies"][:2] == [4, 4]]
    assert len(ready) == 4 and {r["role"] for r in ready} == {"charts", "scanner"}
    assert all(t[0] == 2 for r in ready for a in c.ARMS for t in r[a]["trials"])


if __name__ == "__main__":
    report = analyze()
    if "--check" in sys.argv:
        check_counts(report)
    elif "--lean" in sys.argv:
        lean(report)
    elif "--table" in sys.argv:
        table(report)
    else:
        # One line per role and depth for a reviewable diff.
        print('{"scope": ' + json.dumps(report["scope"]) + ', "rows": [')
        print(",\n".join(json.dumps(row) for row in report["rows"]))
        print("]}")
