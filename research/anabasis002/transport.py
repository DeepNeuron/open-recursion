"""Exact path closure and synchronized evidence updates for PRE-9318."""
from collections import deque
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS = range(4)
STATES = range(16)
ID = tuple(SLOTS)
MODES = ("today", "one_add", "add", "write", "translated")


def read_panel():
    data = json.loads((HERE / "projection.json").read_text())
    if (sha256((HERE / "Panel.lean").read_bytes()).hexdigest() != data["panel_sha256"]
            or data["comparisons"] != 3 or set(data["orders"]) != {"home", "mirror", "turn"}):
        raise ValueError("incomplete panel or stale projection")
    return {name: tuple(order) for name, order in data["orders"].items()}


def loops(panel, conventions=("slot", "position")):
    """Visit (endpoint, original-slot -> current-slot) until saturated."""
    if not conventions or not set(conventions) <= {"slot", "position"}:
        raise ValueError("unknown or missing convention")
    if "home" not in panel or any(tuple(sorted(row)) != ID for row in panel.values()):
        raise ValueError("expected four-slot bijections")
    seen = {("home", ID)}
    todo = deque(seen)
    while todo:
        at, route = todo.popleft()
        for dst in panel:
            if at == dst:
                continue
            for convention in conventions:
                path = route if convention == "slot" else tuple(
                    panel[dst][panel[at].index(x)] for x in route)
                if (dst, path) not in seen:
                    seen.add((dst, path))
                    todo.append((dst, path))
    return sorted(path for at, path in seen if at == "home")


def move(x, route):
    return sum(1 << route[i] for i in SLOTS if x & (1 << i))


def write(x, i, value):
    return x | (1 << i) if value else x & ~(1 << i)


def reachable(x, route, mode):
    """Shortest traces. Keep the same correspondence for an entire run."""
    if mode not in MODES:
        raise ValueError(mode)
    start = (x, move(x, route))
    paths = {start: ""}
    todo = deque([start])
    while todo:
        a, b = todo.popleft()
        trace = paths[a, b]
        if mode == "today" or (mode == "one_add" and trace):
            continue
        for i in SLOTS:
            j = route[i] if mode == "translated" else i
            for on in ((True,) if mode in ("one_add", "add") else (True, False)):
                pair = write(a, i, on), write(b, j, on)
                if pair not in paths:
                    paths[pair] = trace + ("ABCD" if on else "abcd")[i]
                    todo.append(pair)
    return paths


def partition(routes, mode):
    # Equality is transitive even if two witnesses cannot share one history.
    if not routes:
        raise ValueError("empty route family")
    labels = list(STATES)
    for route in routes:
        for x in STATES:
            for a, b in reachable(x, route, mode):
                i, j = labels[a], labels[b]
                if i != j:
                    labels = [i if y == j else y for y in labels]
    return [[i for i in STATES if labels[i] == label] for label in dict.fromkeys(labels)]


def predicates(blocks):
    # Truth-table bit x is the claim's value at state x.
    values = {0}
    for block in blocks:
        mask = sum(1 << i for i in block)
        values |= {t | mask for t in values}
    return values


def report():
    panel = read_panel()
    routes = loops(panel)
    census = {}
    for mode in MODES:
        blocks = partition(routes, mode)
        census[mode] = {"blocks": blocks, "claims": len(predicates(blocks))}
    swap = (1, 0, 2, 3)
    paths = reachable(1, swap, "add")
    words = [w for (a, b), w in paths.items() if (a & 7 == 7) != (b & 7 == 7)]
    endpoints = [move(1, r) for r in routes]
    return {"loops": routes, "regimes": census,
            "single_convention": {c: loops(panel, (c,)) for c in ("slot", "position")},
            "all_abc_shortest": min(words, key=lambda w: (len(w), w)),
            "pooling": {"any_abc_on_every_route": all(x & 7 for x in endpoints),
                        "both_ab_on_one_route": any(x & 3 == 3 for x in endpoints),
                        "both_ab_after_union": all(any(x & i for x in endpoints) for i in (1, 2))}}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
