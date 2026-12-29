"""Exhaust all truth tables. Bits 0..7, 8..15, 16..23 encode J, L and U."""
import json
import sys
from collections import Counter
from itertools import product

X = range(8)
ALL = 2**24 - 1
VISIBLE = 0x0F0F0F


def yes(f, x):
    return (f >> x) & 1


def isotone(f):
    return all(yes(f, i) <= yes(f, i | a) for i in X for a in (1, 2, 4))


RULES = tuple(filter(isotone, range(256)))
WORLDS = tuple(j | (low << 8) | (high << 16)
               for j, low, high in product(RULES, repeat=3) if not (low & ~high))


def target(f):
    return f * 0x010101


def novel(f):
    return f & 15 != f >> 4


def point_rivals(f):
    # No order-boundary formula here. Scan the actual alternatives.
    singleton = 0
    for w in WORLDS:
        delta = w ^ target(f)
        if delta.bit_count() == 1:
            singleton |= delta
    return singleton


def cases():
    for f in RULES:
        need = point_rivals(f)
        for world in WORLDS:
            delta = target(f) ^ world
            yield f, world, delta, need, int(bool(delta & need))


def panels():
    # Digit zero is missing, one is no, two is yes. Low digit first.
    for index in range(3**8):
        digits = [(index // 3**x) % 3 for x in X]
        options = [f for f in RULES
                   if all(d == 0 or yes(f, x) == d - 1 for x, d in enumerate(digits))]
        yield index, sum(1 << f for f in options)


def census():
    by_rule = {}
    for f, world, delta, need, hit in cases():
        if hit != bool(delta):
            raise ValueError((f, world, "unseparated alternative"))
        row = by_rule.setdefault(f, dict(
            novel=novel(f), certificate=need, size=need.bit_count(),
            remaining=(need & ~VISIBLE).bit_count(), full=0,
            blind=dict(both=0, warrant_only=0, action_only=0, neither=0)))
        row["full"] += not delta
        if not delta & VISIBLE:
            warrant = not delta & 255
            action = not delta >> 8
            category = (("neither", "action_only"), ("warrant_only", "both"))[warrant][action]
            row["blind"][category] += 1
    totals = sum((Counter(r["blind"]) for r in by_rule.values()), Counter())
    panel = Counter()
    for _, options in panels():
        n = options.bit_count()
        panel["inconsistent" if not n else "unique" if n == 1 else "ambiguous"] += 1
        if n == 1 and novel(options.bit_length() - 1):
            panel["unique_novel"] += 1
    return dict(worlds=len(WORLDS), proposals=len(RULES), novel=sum(map(novel, RULES)),
                blind=dict(totals), panels=dict(panel), rules=by_rule)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for source in (cases, panels):
            for row in source():
                print(*row)
    else:
        print(json.dumps(census(), indent=2, sort_keys=True))
