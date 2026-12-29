"""Replay by re-executing commands, checking state transitions and deduplication."""
import csv
import json
from pathlib import Path
import sys

from . import lab, panel as p

RAW = Path(__file__).with_name("panel.csv")
METRICS = ("first", "both_branches", "two_probes", "repeated", "complete",
           "separated", "correct", "justified", "full_layouts")


def load(path=RAW):
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if tuple(next(rows, ())) != p.HEADER:
            raise ValueError("schema")

        def request(meta, prompt):
            row = next(rows, [])
            if row[:4] != meta:
                raise ValueError("unexpected public state or digest")
            return row[4:]

        logs = [p.play(s, request) for s in range(6)]
        if next(rows, None) is not None:
            raise ValueError("trailing data")
        return logs


def metrics(episodes, guided, arm):
    first = branches = full = 0
    all_ends = []
    for layout in range(3):
        group = [episodes[guided, layout, arm, w] for w in range(4)]
        all_ends.extend(group)
        root = all(t.trace and t.trace[0][0] == layout for t in group)
        first += root
        branches += root and all(len(t.trace) == 2 and len(t.candidates()) == 1 for t in group)
        full += all(t.success() for t in group)
    counts = [
        first, branches,
        sum(len(t.trace) == 2 for t in all_ends),
        sum(len(t.trace) == 2 and t.trace[0][0] == t.trace[1][0] for t in all_ends),
        sum(t.terminal in lab.CLAIMS for t in all_ends),
        sum(len(t.trace) == 2 and len(t.candidates()) == 1 for t in all_ends),
        sum(t.terminal == lab.CLAIMS[t.world] for t in all_ends),
        sum(t.success() for t in all_ends), full,
    ]
    return dict(zip(METRICS, counts, strict=True))


def analyze(logs):
    results = {}
    any_pass = False
    for arm, name in enumerate(p.ARMS):
        seats = {}
        for seat, (copies, eps) in zip(p.SEATS, logs, strict=True):
            seats[seat] = dict(copy=sum(lab.parse(row[arm]) == cmd for row, cmd in
                                        zip(copies, p.COPIES, strict=True)),
                               self=metrics(eps, False, arm), guided=metrics(eps, True, arm))
            any_pass |= seats[seat]["self"]["justified"] == 12
        totals = {mode: {k: sum(t[mode][k] for t in seats.values()) for k in METRICS}
                  for mode in ("self", "guided")}
        results[name] = dict(copy=sum(t["copy"] for t in seats.values()), **totals, seats=seats)
    return dict(verdict="supports" if any_pass else "refutes", arms=results)


def emit(logs):
    data = analyze(logs)
    for s, (copies, eps) in enumerate(logs):
        for arm in range(4):
            print(s, arm, " ".join(lab.parse(row[arm]).replace(" ", "_") for row in copies))
            for guided in (False, True):
                for l in range(3):
                    for w in range(4):
                        t = eps[guided, l, arm, w]
                        print(lab.history(t.trace), t.terminal.replace(" ", "_"),
                              len(t.candidates()), int(t.success()))
                print(*metrics(eps, guided, arm).values())
    print(data["verdict"])


if __name__ == "__main__":
    records = load()
    if sys.argv[1:] == ["--lean"]:
        emit(records)
    else:
        print(json.dumps(analyze(records), indent=2))
