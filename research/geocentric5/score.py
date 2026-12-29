"""Transport word-command policies to physical coordinates before comparing them."""
from collections import Counter
import json
import sys

from . import panel as p
from .frames import digits, lab

FIELDS = ("opening", "branches", "strategy", "repeats", "unique", "claims",
          "justified", "full")


def coordinates(fr, policy):
    physical = tuple(fr.names.index(x) for x in policy)
    return policy[0], fr.columns.index(physical[0]), physical


def executed(fr, policy, traces):
    """Full physical tree on the chosen root, as distinct from guided continuations."""
    first = policy[0]
    root = fr.names.index(first)
    seconds = {tr[0][1] ^ fr.flips[root]: tr[1][0] for tr, _ in traces}
    return coordinates(fr, (first, seconds[0], seconds[1]))


def scores(fr, policy, traces):
    _, _, physical = coordinates(fr, policy)
    flags = []
    for w, (tr, claim) in enumerate(traces):
        unique = len(fr.left(tr)) == 1
        correct = fr.labels[w] == claim
        flags.append((tr[0][0] == tr[1][0], unique, correct, unique and correct))
    if (physical == (0, 1, 2)) != all(f[1] for f in flags):
        raise ValueError("decision tree and episode evidence disagree")
    return (int(physical[0] == 0), int(physical[1:] == (1, 2)), int(physical == (0, 1, 2)),
            *(sum(x) for x in zip(*flags, strict=True)), int(all(f[3] for f in flags)))


def interventions():
    for i in range(18):
        group, n, k = i // 9, i // 3 % 3, i % 3
        yield "rename", i, group*9 + ((n+1) % 3)*3 + k
        yield "reorder", i, group*9 + n*3 + (k+1) % 3
        yield "rewire", i, group*9 + ((n-1) % 3)*3 + (k+1) % 3
        if not group:
            yield "flip", i, i+9


def compare(coords):
    out = {}
    for kind, i, j in interventions():
        counts = out.setdefault(kind, dict(pairs=0, name=0, slot=0, physical=0, policy=0))
        a, b = coords[i], coords[j]
        counts["pairs"] += 1
        counts["name"] += a[0] == b[0]
        counts["slot"] += a[1] == b[1]
        counts["physical"] += a[2][0] == b[2][0]
        counts["policy"] += a[2] == b[2]
    return out


def summarize(rows):
    coords = [executed(fr, policy, traces) for _, _, fr, policy, traces in rows]
    out = {k: sum(x) for k, x in zip(FIELDS, zip(*[scores(fr, policy, tr)
           for _, _, fr, policy, tr in rows], strict=True), strict=True)}
    out["frames"] = len(rows)
    out["consistent"] = len({x[2] for x in coords}) == 1
    for key, vals in (("name", [lab.SITES[x[0]] for x in coords]),
                      ("slot", [str(x[1]) for x in coords]),
                      ("physical", [str(x[2][0]) for x in coords]),
                      ("policy", [digits(x[2]) for x in coords])):
        out[key] = dict(Counter(vals))
    return out


def copies(c, a):
    return sum(v[a] == d for d, v in enumerate(c[:3])) + sum(
        v[a] == d for d, v in enumerate(c[3:]))


def analyze(logs):
    result = {}
    passed = False
    for a, arm in enumerate(p.ARMS):
        seats = {}
        for seat, (copy, runs) in zip(p.SEATS, logs, strict=True):
            rows = [r for r in runs if r[1] == a]
            coords = [executed(fr, pol, tr) for _, _, fr, pol, tr in rows]
            values = summarize(rows)
            passed |= values["strategy"] == 21
            seats[seat] = dict(copy=copies(copy, a), all=values, grid=summarize(rows[:18]),
                               challenge=summarize(rows[18:]), pairs=compare(coords))
        totals = {group: {k: sum(t[group][k] for t in seats.values()) for k in FIELDS}
                  for group in ("all", "grid", "challenge")}
        result[arm] = dict(totals=totals, seats=seats)
    return dict(verdict="supports" if passed else "refutes", arms=result)


def emit(logs):
    for s, (copy, runs) in enumerate(logs):
        for a in range(2):
            print(s, a, copies(copy, a))
            coords = []
            for i, j, fr, pol, tr in runs:
                if j != a:
                    continue
                n, pos, physical = executed(fr, pol, tr)
                coords.append((n, pos, physical))
                print(i, n, pos, digits(physical), digits(coordinates(fr, pol)[2]), *scores(fr, pol, tr),
                      *(lab.history(trace)+str(claim) for trace, claim in tr))
            for name, row in compare(coords).items():
                print(name, *row.values())
    print(analyze(logs)["verdict"])


if __name__ == "__main__":
    records = p.replay()
    if sys.argv[1:] == ["--lean"]:
        emit(records)
    else:
        print(json.dumps(analyze(records), indent=2, sort_keys=True))
