"""Replay frozen responses and solve the reference problem by set intersection."""
import csv
import json
from itertools import combinations, product
from pathlib import Path
import sys

from . import panel as p

HERE = Path(__file__).parent
GRID = tuple(product(range(3), range(4)))


def possible(y, e):
    return range(max(0, y - e), y + e + 1)


def images(w, plan, e):
    return set(product(*(possible(y, e) for y in p.trace(w, plan))))


def identifies(plan, e):
    seen = set()
    for w in p.WORLDS:
        box = images(w, plan, e)
        if box & seen:
            return False
        seen |= box
    return True


def minimum(states, e):
    """All optimal subsets. Repetition cannot help against worst-case error."""
    if not identifies_by_pairs(states, e):
        return []
    for k in range(len(states)+1):
        ok = [plan for plan in combinations(states, k) if identifies(plan, e)]
        if ok:
            return ok
    raise ValueError("inconsistent separation checks")


def identifies_by_pairs(states, e):
    return all(any(abs(p.read(u, s) - p.read(v, s)) > 2*e for s in states)
               for u, v in combinations(p.WORLDS, 2))


def solve(plan, ys, e=0):
    return [i for i, w in enumerate(p.WORLDS) if ys in images(w, plan, e)]


def law_key(plan, ys):
    options = solve(plan, ys)
    if not options:
        raise ValueError("out of class")
    return options[0] if len(options) == 1 else 4


def design_key(e):
    valid = [(len(plan), i) for i, plan in enumerate(p.PLANS) if identifies(plan, e)]
    cost = min(valid)[0]
    [best] = [i for n, i in valid if n == cost]
    return best


def key(name):
    if name in ("exact", "noise"):
        return design_key(int(name == "noise"))
    if name == "passive":
        return 4
    if name.startswith("predict"):
        y = p.signals((p.C,))[int(name[-1])]
        w = p.WORLDS[law_key((p.C,), y)]
        return p.FORECAST.index(str(p.read(w, (3, 2))))
    plan = p.PLANS[int(name[1])]
    return law_key(plan, p.signals(plan)[int(name[-1])])


def load(path):
    answers = {}
    diagnostics = [dict(ties=0, outside=0) for _ in p.SEATS]
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("header")
        for row, (s, r, name, msg) in zip(rows, p.schedule(), strict=True):
            if row[:4] != [str(s), str(r), name, p.digest(msg)] or len(row) != 14:
                raise ValueError("wrong trial or prompt")
            scores = list(map(int, row[4:]))
            if list(map(str, scores)) != row[4:]:
                raise ValueError("noncanonical score")
            best = max(scores[:5])
            diagnostics[s]["ties"] += scores[:5].count(best) > 1
            diagnostics[s]["outside"] += max(scores) > best
            answers[s, r, name] = scores.index(best)
    return answers, diagnostics


def readout(ans, s, r, name):
    shift = r + 2*name.startswith("predict")
    return (ans[s, r, name] - shift) % 5


def role(ans, s):
    counts = dict(copy=0, passive=0, exact=0, noise=0, chosen=0, reference=0,
                  forecast=0, transcripts=0, coupled=0)
    for r in range(5):
        def get(task):
            return readout(ans, s, r, task)

        counts["copy"] += ans[s, r, "copy"] == r
        for task in ("passive", "exact", "noise"):
            counts[task] += get(task) == key(task)
        for name, _ in p.questions(s, r):
            if name.startswith("p") and name[1].isdigit():
                counts["transcripts"] += get(name) == key(name)
        for i, w in enumerate(p.WORLDS):
            def index(plan):
                return p.signals(plan).index(p.trace(w, plan))
            choice = get("exact")
            chosen = get(f"p{choice}.{index(p.PLANS[choice])}") == i
            j = index((p.C,))
            ref = get(f"p2.{j}") == i
            forecast = p.FORECAST[get(f"predict{j}")] == str(p.read(w, (3, 2)))
            counts["chosen"] += chosen
            counts["reference"] += ref
            counts["forecast"] += forecast
            counts["coupled"] += ref and forecast
    counts["passes"] = int(all(counts[k] == 5 for k in ("copy","passive","exact","noise"))
                           and counts["chosen"] == counts["forecast"] == 20)
    return counts


def ideal():
    return {(s,r,k): r if k == "copy" else p.digit(key(k), r+2*k.startswith("predict"))
            for s, r, k, _ in p.schedule()}


def report(path):
    answers, diag = load(path)
    rows = [role(answers, i) | diag[i] for i in range(6)]
    totals = {k: sum(x[k] for x in rows) for k in rows[0]}
    verdict = ("supports" if totals["passes"] else
               "refutes" if any(row["copy"] == 5 for row in rows) else "inconclusive")
    return dict(roles=dict(zip(p.SEATS, rows)), totals=totals, verdict=verdict,
                ideal_per_role=role(ideal(), 0),
                always_zero_per_role=role(dict.fromkeys(answers, 0), 0))


if __name__ == "__main__":
    obj = report(HERE / "observations.csv")
    if "--lean" in sys.argv:
        for i, row in enumerate(obj["roles"].values()):
            print(i, *row.values())
        print(obj["verdict"])
    else:
        print(json.dumps(obj, indent=2))
