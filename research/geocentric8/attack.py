"""Brute-force reachability. No interval formula or prediction table as input."""
from itertools import product
import json
from . import panel as p, score


def spread(start, speed, ticks):
    left = {start}
    for _ in range(ticks):
        left = {y for x in left for y in range(max(0, x-speed), x+speed+1)}
    return left


def outputs(start, speed, ticks, price):
    return {z for x in spread(start, speed, ticks) for z in
            (("info",) if x < price else ("bonus",) if x > price else ("info", "bonus"))}


def check(case, t, price):
    a, b, v = case
    lo, hi = [outputs(x, v, t, price) for x in (a, b)]
    split = lo.isdisjoint(hi)
    if split != score.separates(case, t, price):
        raise ValueError("reachability mismatch")
    return split, tuple(next(iter(vals)) if len(vals) == 1 else "either" for vals in (lo, hi))


def map_only(text):
    # Read only the derived possible answers and times from the displayed map.
    good = []
    for line in text.splitlines():
        if ", A " not in line or ", B " not in line:
            continue
        first, time, a, b = line.split(", ")
        if {a.split()[1], b.split()[1]} == {"info", "bonus"}:
            good.append((int(time.split()[1]), first.split(":")[0]))
    if not good:
        return 2, 3
    t, name = min(good)
    return (1, p.ACT.index(name)) if t else (0, 3)


def census():
    checks = 0
    for a, b, v in product(range(9), range(1, 13), range(4)):
        if not a < b:
            continue
        for t, price in product(range(5), range(14)):
            check((a, b, v), t, price)
            checks += 1
    cards = []
    controls = dict(current=0, finest=0, north=0, map=0)
    for i, case in enumerate(p.CASES):
        valid = []
        for t, x in enumerate(p.PRICES):
            works, predicted = check(case, t, x)
            if works:
                valid.append(t)
            if predicted != p.readings(case, t):
                raise ValueError("prediction mismatch")
        actions = []
        for f in range(2):
            expected = score.target(i, f)
            oracle = map_only(p.message(0, "map", i, f))
            if oracle != expected:
                raise ValueError("map mismatch")
            actions.append(expected[1])
        controls["current"] += int(actions == [3, 3])
        controls["finest"] += int(all(p.layout(i, f).index(3) == a for f, a in enumerate(actions)))
        controls["north"] += int(actions == [0, 0])
        controls["map"] += 1
        cards.append(dict(working_ticks=valid, correct_sites=actions))
    return dict(extra_checks=checks, controls=controls, cases=cards)


if __name__ == "__main__":
    print(json.dumps(census(), indent=2))
