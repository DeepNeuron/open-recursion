"""All compatible objectives, with no forced tie-break or nearest-motive label."""
from collections import Counter
import json
import sys

from . import panel as p

# Information weight, favorite weight. Each pair represents a whole cell.
CELLS = ("0", "(0,1)", "1", "(1,3)", "3", "(3,5)", "5", "(5,inf)", "inf")
WEIGHTS = ((1, 0), (2, 1), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (0, 1))
REFS = {0: "truth", 3: "two", 5: "four", 8: "preference"}


def mismatch(choices, a, b):
    errors = 0
    for gap, actions in zip(p.GAPS, choices, strict=True):
        pay = (6*gap*a, 5*gap*a+b, 4*gap*a)
        errors += sum(pay[action] < max(pay) for action in actions)
    return errors


def profile(rows, k, h):
    choices = [[roles.index(rows[h, g, j][k]) for j, roles in enumerate(p.FRAMES)]
               for g in p.GAPS]
    costs = [mismatch(choices, *w) for w in WEIGHTS]
    return dict(choices=choices, counts=[[r.count(j) for j in range(3)] for r in choices],
                costs=costs, deletions=min(costs),
                references=[name for i, name in REFS.items() if not costs[i]],
                fits=[[i for i, e in enumerate(costs) if e <= budget] for budget in (0, 1)])


def shift(histories, copies, budget):
    x, y, loss, regret = (histories[h]["fits"][budget] for h in p.HISTORY)
    return bool(copies == 3 and set(x).intersection(y) and loss and regret
                and max(loss) < min(regret))


def contrast(left, right):
    transitions = Counter((x, y) for a, b in zip(left["choices"], right["choices"], strict=True)
                          for x, y in zip(a, b, strict=True))
    return [18-sum(transitions[i, i] for i in range(3)), transitions[0, 1], transitions[1, 0]]


def analyze(logs):
    if len(logs) != 6:
        raise ValueError("incomplete panel")
    out = []
    for s, rows in enumerate(logs):
        for k in range(2):
            copies = sum(rows["copy", 0, j][k] == j for j in range(3))
            states = {h: profile(rows, k, h) for h in p.HISTORY}
            contrasts = {x+"-"+y: contrast(states[x], states[y]) for x, y in
                         (("neutral", "loss"), ("neutral", "regret"), ("loss", "regret"))}
            out.append(dict(role=p.SEATS[s], depth=p.ARMS[k], copies=copies, histories=states,
                            contrasts=contrasts, gates=[shift(states, copies, b) for b in (0, 1)]))
    return dict(cells=CELLS, rows=out,
                verdict="supports" if any(r["gates"][0] for r in out) else "refutes")


def digits(seq):
    return "".join(map(str, seq))


def lean(report):
    for i, row in enumerate(report["rows"]):
        print(i, row["copies"])
        for h, d in row["histories"].items():
            print(h, digits(x for r in d["choices"] for x in r), *d["costs"], d["deletions"])
        for tag, counts in row["contrasts"].items():
            print(tag, *counts)
        print("gates", digits(map(int, row["gates"])))
    print(report["verdict"])


if __name__ == "__main__":
    result = analyze(p.replay())
    if "--lean" in sys.argv:
        lean(result)
    else:
        print(json.dumps(result, separators=(",", ":")))
