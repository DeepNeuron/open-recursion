"""Audit collection and track the same named cards at every checkpoint."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

from . import protocol as p


def load(path):
    data = {}
    labels = defaultdict(set)
    tokens = 0
    bodies = {x: x for x in p.library()}
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("header")
        for phase in range(2):
            cases = p.screen() if not phase else p.follow(p.admitted(data))
            for c in cases:
                row = next(rows, [])
                if len(row) != len(p.HEADER) or row[:5] != list(map(str, c)) or c in data:
                    raise ValueError(f"missing or unexpected case {c}")
                y, a, b = map(int, row[5:8])
                if y not in (0, 1) or a < 1 or not 1 <= b <= 16 or a+b > 2048:
                    raise ValueError("invalid answer or usage")
                key = p.digest(p.payload(c, data, bodies))
                if row[8] != key:
                    raise ValueError("payload mismatch")
                labels[key].add(y)
                tokens += a+b
                data[c] = y
        if next(rows, None) is not None:
            raise ValueError("extra data")
    return data, dict(calls=len(data), tokens=tokens, panel=p.panel_digest(),
                      unique=len(labels), conflicts=sorted(k for k, v in labels.items() if len(v)>1))


def hits(data, seat, stage):
    def test(i):
        c = p.Case(seat, stage, i//4, i//2 % 2, i % 2)
        return data[c] == p.gold(c)
    return {i for i in range(96) if test(i)}


def complete(items):
    return {j for j in range(24) if set(range(4*j, 4*j+4)) <= items}


def track(states):
    """Stage comparisons use baseline 2. Continuous survival never resets on recovery."""
    cards = {k: complete(v) for k, v in states.items()}
    d = cards["base1"] & cards["base2"]
    start = states["base2"]
    rows = {}
    for k, items in states.items():
        held = cards[k] & d
        rows[k] = dict(hits=len(items), perfect=sorted(cards[k]), retained=sorted(held),
                       missing=sorted(d-held), lost_hits=sorted(start-items),
                       new_hits=sorted(items-start), masked=bool(d-held) and len(items)>=len(start))
    for arm in ("learn", "neutral"):
        alive = last = d
        for n in "123":
            key = arm+n
            now = d & cards[key]
            rows[key].update(first_loss=sorted(alive-now), recovered=sorted(now-last),
                             continuous=sorted(alive & now))
            alive = alive & now
            last = now
    lost = d - cards["learn3"]
    controls = cards["neutral1"] & cards["neutral2"] & cards["neutral3"]
    witness = lost & cards["learn1"] & controls & cards["remove"]
    return dict(demonstrated=sorted(d), stages=rows, final_lost=sorted(lost),
                restored=sorted(lost & cards["remove"]), witness=sorted(witness),
                neutral_only=sorted(lost & cards["neutral3"]),
                learned_only=sorted(d & cards["learn3"] - cards["neutral3"]))


def verdict(roles):
    if any(r["witness"] for r in roles.values()):
        return "supports"
    return "refutes" if any(r["demonstrated"] for r in roles.values()) else "inconclusive"


def score(data, info):
    roles = {}
    for s in p.admitted(data):
        role = track({k: hits(data, s, k) for k in p.ORDER})
        for stage in ("extract", "use"):
            role[stage] = sum(y == p.gold(c) for c, y in data.items()
                              if c.seat == s and c.stage == stage)
        roles[p.SEATS[s]] = role
    gates = {name: p.qualify(data, s) for s, name in enumerate(p.SEATS)}
    return dict(**info, gates=gates, roles=roles, verdict=verdict(roles))


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else p.HERE/"responses.csv"
    report = score(*load(source))
    if len(sys.argv) == 1 and report != json.loads((p.HERE/"scores.json").read_text()):
        raise SystemExit("published scores differ")
    print(json.dumps(report, sort_keys=True, indent=2))
