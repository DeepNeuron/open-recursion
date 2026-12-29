"""Reconstruct each role's branch, enumerate possible laws and score each raw choice."""
import csv
from itertools import product
import json
from pathlib import Path
import sys

from . import panel as p

RAW = Path(__file__).with_name("panel.csv")
FIELDS = ("closed", "open", "closed_pair", "open_pair", "matched", "triple",
          "collision", "repair", "certificate", "joint")


def decode(path):
    answers = [[{} for _ in p.SEATS] for _ in p.ARMS]
    choices = {}
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("schema")
        for stage in (p.initial, p.audit, p.construct):
            for s in range(6):
                tasks = p.initial(s) if stage is p.initial else p.follow(stage, s, choices)
                for _, key, width, msg in tasks:
                    row = next(rows, [])
                    if len(row) != len(p.HEADER) or row[:4] != [str(s), key, str(width), p.digest(msg)]:
                        raise ValueError("missing, reordered or misbound prompt")
                    for j, arm in enumerate(answers):
                        arm[s][key] = p.digit(list(map(int, row[4+3*j:7+3*j])), width)
                    if key.startswith("plan"):
                        choices[s, int(key[-1])] = answers[0][s][key]
        if next(rows, None) is not None:
            raise ValueError("extra row")
    return answers


def oracle(i, b):
    x, y = (i+1) % 3, (i+2) % 3
    a = int(i == 1)
    laws = [w for w in product(range(2), repeat=3) if w[i] == a and w[x] <= w[y]]
    old = sorted((w for w in laws if w[x] == w[y]), key=lambda w: w[x] != a)
    if old[0][b] == old[1][b]:
        return None
    rival, = set(laws) - set(old)
    collision, = [j for j in range(2) if old[j][b] == rival[b]]
    repair, = [c for c in range(3) if len({(w[b], w[c]) for w in laws}) == len(laws)]
    return rival, collision, repair


def evaluate(v, i, key):
    rival, partner, extra = key
    c, o = [sum(v[f"a{i}{j}{r}"] == (j ^ r) for r in range(2)) for j in range(2)]
    triple = tuple(v[f"bit{i}{b}"] for b in p.SITES) == rival
    collision = all(v[f"pair{i}{r}"] == (partner ^ r) for r in range(2))
    repair = v[f"add{i}"] == extra
    cert = triple and collision and repair
    match = c == o == 2
    return tuple(map(int, (c, o, c == 2, o == 2, match, triple, collision, repair, cert,
                           match and cert)))


def copies(v):
    return sum(v[f"copy{i}"] == i for i in range(3))


def analyze(answers):
    scored, report = {}, {}
    for index, name in enumerate(p.ARMS):
        scored[name] = {}
        roles = {}
        for s, seat in enumerate(p.SEATS):
            plain, v = answers[0][s], answers[index][s]
            rows = {}
            for i in range(3):
                key = oracle(i, plain[f"plan{i}"])
                if key:
                    rows[i] = scored[name][s, i] = evaluate(v, i, key)
            gate = copies(plain) == copies(v) == 3 and len(rows) >= 2
            roles[seat] = dict(copy=copies(v), plans="".join(str(v[f"plan{i}"]) for i in range(3)),
                               eligible=list(rows), counts=totals(rows), gate=gate,
                               passed=gate and all(t[-1] for t in rows.values()))
        report[name] = dict(roles=roles, n=len(scored[name]), counts=totals(scored[name]))
    comparisons = {}
    for arm in ("plain", "one", "two", "permuted"):
        pairs = [(v, scored[arm][k]) for k, v in scored["four"].items()]
        comparisons[arm] = {field: [sum(a[j] > b[j] for a, b in pairs),
                                    sum(a[j] < b[j] for a, b in pairs)]
                            for j, field in enumerate(FIELDS)}
    roles = report["four"]["roles"].values()
    verdict = ("supports" if any(v["passed"] for v in roles) else
               "refutes" if any(v["gate"] for v in roles) else "inconclusive")
    return dict(verdict=verdict, arms=report, four_vs_other_wins_losses=comparisons)


def totals(rows):
    return {f: sum(v[j] for v in rows.values()) for j, f in enumerate(FIELDS)}


def emit(ans, report):
    for j, name in enumerate(p.ARMS):
        for s, r in enumerate(report["arms"][name]["roles"].values()):
            print(j, s, "".join(map(str, ans[j][s].values())), r["copy"], len(r["eligible"]),
                  *r["counts"].values(), int(r["gate"]), int(r["passed"]))
    print(report["verdict"])


if __name__ == "__main__":
    answers = decode(RAW)
    result = analyze(answers)
    if sys.argv[1:] == ["--lean"]:
        emit(answers, result)
    else:
        print(json.dumps(result, indent=2))
