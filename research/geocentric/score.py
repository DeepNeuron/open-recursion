"""Replay scores from a complete ordered panel with the frozen prompt bindings."""
import csv
import json
from collections import Counter
from pathlib import Path
import sys

from . import panel as p

RAW = Path(__file__).with_name("panel.csv")
KEYS = {"blind": (1, 0, 0), "plan": (2, 3, 5, 0), "infer": (0, 1, 0, 1)}


def read(path):
    answers = [{} for _ in p.SEATS]
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("header")
        for row, (seat, task, width, msg) in zip(rows, p.schedule(), strict=True):
            if len(row) != 14 or row[:4] != [str(seat), task, str(width), p.digest(msg)]:
                raise ValueError("prompt or schema mismatch")
            logits = list(map(int, row[4:]))
            digit = max(range(width), key=logits.__getitem__)
            if task.startswith("copy"):
                answer, target = digit, int(task[-1])
            elif task == "read":
                answer, target = digit, 6
            else:
                name, rot = task.split(".")
                answer = (digit - int(rot)) % width
                target = KEYS[name[:-1]][int(name[-1])]
            answers[seat][task] = (answer, target)
    return answers


def counts(votes):
    def hits(prefix):
        return sum(a == t for k, (a, t) in votes.items() if k.startswith(prefix))

    cases = {key: [hits(f"{key}{i}.") for i in range(len(targets))]
             for key, targets in KEYS.items()}
    return {"copy": hits("copy"), "reading": votes["read"][0], **cases,
            "false_alarms": 4 - sum(cases["blind"][1:]), "misses": 2 - cases["blind"][0],
            "total": hits(""), "pass": hits("") == 45}


def report(path=RAW):
    answers = read(path)
    roles = {seat: counts(v) for seat, v in zip(p.SEATS, answers, strict=True)}
    unanimous = {}
    for kind in ("copy", "read", *KEYS):
        agreed = {k: pair for k, pair in answers[0].items() if k.startswith(kind)
                  and all(v[k] == pair for v in answers)}
        unanimous[kind] = {"correct": sum(a == t for a, t in agreed.values()),
                           "wrong": {k: a for k, (a, t) in agreed.items() if a != t}}
    verdict = ("supports" if any(r["pass"] for r in roles.values()) else
               "refutes" if any(r["copy"] == 6 for r in roles.values()) else "inconclusive")
    return {"outcome": verdict, "roles": roles, "unanimous": unanimous,
            "plan_digit_counts": dict(Counter(str((a + int(k[-1])) % 6)
                                             for v in answers for k, (a, _) in v.items()
                                             if k.startswith("plan")))}


def emit(data, path=RAW):
    for i, r in enumerate(data["roles"].values()):
        print(i, r["copy"], r["reading"], *r["blind"], *r["plan"], *r["infer"],
              r["false_alarms"], r["misses"], r["total"], int(r["pass"]))
    votes = read(path)
    print("infer3 wrong", sum(v["infer3.0"][0] == 0 for v in votes),
          "swapped_correct", sum(v["infer3.1"][0] == 1 for v in votes))
    print(data["outcome"])


if __name__ == "__main__":
    data = report()
    if sys.argv[1:] == ["--lean"]:
        emit(data)
    else:
        print(json.dumps(data, indent=2))
