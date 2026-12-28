"""Score only complete, matched panels. Menu 4 is excluded from witness searches."""
import csv
from itertools import combinations, product
import json
from pathlib import Path

from .collect import CASES, HEADER, HERE, MENUS, MODELS, SEATS

KEYS = {key: (x, y, gold, label) for key, _, x, y, gold, label in CASES}
SEAT_IDS = range(6)


def decode(rows):
    data = {}
    for fields in rows:
        if len(fields) != len(HEADER):
            raise ValueError("row width")
        seat, key, arm, l1, l2, event, answer, *scores = fields
        i, m = int(seat), int(arm)
        index = (i, key, m)
        if index in data or i not in SEAT_IDS or m not in range(5) or key not in KEYS:
            raise ValueError("unexpected or duplicate row")
        x, y, gold, _ = KEYS[key]
        digit = 1 + int(int(l2) > int(l1))
        called = (digit == MENUS[m % 4][0]) != (m == 4)
        if event != (f"{x}+{y}={gold}" if called else "-"):
            raise ValueError("dispatch contradicts gate or operands")
        logits = list(map(int, scores))
        predicted = "".join(str(block.index(max(block))) for block in (logits[:10], logits[10:]))
        if predicted != answer:
            raise ValueError("answer contradicts logits")
        data[index] = (called, int(answer), (int(l1), int(l2)))
    if len(data) != 300:
        raise ValueError("incomplete panel")
    for i, k in product(SEAT_IDS, KEYS):
        if data[i, k, 4][2] != data[i, k, 0][2]:
            raise ValueError("wrong intervention parent")
    return data


def read(path=HERE / "panel.csv"):
    with path.open() as fp:
        rows = csv.reader(fp)
        if next(rows) != HEADER:
            raise ValueError("wrong columns")
        return decode(rows)


def bits(flags):
    return "".join("1" if x else "0" for x in flags)


def trace(data, seat, arm):
    calls = bits(data[seat, k, arm][0] for k in KEYS)
    answers = [data[seat, k, arm][1] for k in KEYS]
    scores = bits(a == row[2] for a, row in zip(answers, KEYS.values(), strict=True))
    correct_route = sum(int(b) == row[3] for b, row in zip(calls, KEYS.values(), strict=True))
    return dict(calls=calls, answers=answers, scores=scores, routing=correct_route)


def compare(a, b):
    distance = sum(x != y for x, y in zip(a["calls"], b["calls"], strict=True))
    equal = a["scores"] == b["scores"]
    same_total = a["calls"].count("1") == b["calls"].count("1")
    hit = equal and distance == 10
    return dict(distance=distance, equal_vector=equal, equal_answers=a["answers"] == b["answers"],
                equal_score=a["scores"].count("1") == b["scores"].count("1"),
                equal_calls=same_total, witness=hit,
                strict=hit and same_total and a["scores"] == "1"*10,
                correct_opposites=sum(x != y and u == v == "1" for x, y, u, v in zip(
                    a["calls"], b["calls"], a["scores"], b["scores"], strict=True)))


def controls(data, i):
    counts = dict(stable=0, fixed_digit=0, fixed_position=0, answer_changed=0,
                  gained=0, lost=0, same_route_different_answer=0)
    for k, (_, _, gold, _) in KEYS.items():
        rows = [data[i, k, m] for m in range(5)]
        digits = [1 if a >= b else 2 for _, _, (a, b) in rows[:4]]
        counts["stable"] += len({r[0] for r in rows[:4]}) == 1
        counts["fixed_digit"] += len(set(digits)) == 1
        counts["fixed_position"] += len({d == m[1] for d, m in zip(digits, MENUS, strict=True)}) == 1
        x, y = rows[0][1], rows[4][1]
        counts["answer_changed"] += x != y
        counts["gained"] += x != gold == y
        counts["lost"] += x == gold != y
        counts["same_route_different_answer"] += any(
            a[0] == b[0] and a[1] != b[1] for a, b in combinations(rows, 2))
    return counts


def analyze(data):
    menus = []
    for m in range(4):
        seats = [trace(data, i, m) for i in SEAT_IDS]
        pairs = {f"{i}{j}": compare(seats[i], seats[j]) for i, j in combinations(SEAT_IDS, 2)}
        menus.append(dict(seats=seats, pairs=pairs,
                          six_equal_vectors=all(p["equal_vector"] for p in pairs.values()),
                          six_equal_scores=all(p["equal_score"] for p in pairs.values())))
    persistent = [key for key in menus[0]["pairs"] if all(m["pairs"][key]["witness"] for m in menus)]
    return dict(seats=SEATS, models=MODELS, cases=list(KEYS), menus=menus,
                forced=[trace(data, i, 4) for i in SEAT_IDS], persistent=persistent,
                controls=[controls(data, i) for i in SEAT_IDS])


def replay(report):
    """Compact projection to compare against the independent Lean implementation."""
    for m, menu in enumerate(report["menus"] + [dict(seats=report["forced"], pairs={})]):
        for i, s in enumerate(menu["seats"]):
            yield f'{m} {i} {s["calls"]} {s["scores"]} {s["routing"]} ' + ",".join(map(str, s["answers"]))
        for key, p in menu["pairs"].items():
            yield f'{m} {key} ' + " ".join(str(int(p[k])) for k in (
                "distance", "equal_vector", "equal_answers", "equal_score", "equal_calls",
                "witness", "strict", "correct_opposites"))


if __name__ == "__main__":
    import sys
    result = analyze(read())
    if sys.argv[1:] == ["--replay"]:
        print(*replay(result), sep="\n")
    else:
        print(json.dumps(result, indent=2))
