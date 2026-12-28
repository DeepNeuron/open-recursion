"""Replay every request and report the identities behind aggregate recovery."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

from . import protocol as p


def load(path):
    data, picked = {}, {}
    bodies = {x: x for x in p.library()}
    counts, tokens = Counter(), Counter()
    labels = defaultdict(set)
    distinct = defaultdict(set)
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("header")
        for c in p.panel(data):
            row = next(rows, [])
            if len(row) != len(p.HEADER) or row[:6] != list(map(str, c)) or c in data:
                raise ValueError(f"unexpected case {c}")
            y, a, b = map(int, row[6:9])
            if y not in (0,1) or a < 1 or not 1 <= b <= 16 or a+b > 2048:
                raise ValueError("answer or usage")
            if c.stage in p.ARMS and c.seat not in picked:
                picked[c.seat] = p.bundle(data, c.seat)
            key = p.digest(p.payload(c, data, bodies, picked.get(c.seat)))
            if key != row[-1]:
                raise ValueError("request mismatch")
            data[c] = y
            labels[key].add(y)
            counts[key] += 1
            tokens[c.stage] += a+b
            distinct[c.stage].add(key)
        if next(rows, None) is not None:
            raise ValueError("extra rows")
    expected = 768 + 320*len(p.admitted(data)) + 144*sum(
        len(p.stable(data, s, "base", 24)) for s in picked)
    if len(data) != expected:
        raise ValueError("call count")
    return data, dict(calls=len(data), tokens=sum(tokens.values()), stage_tokens=dict(tokens),
                      panel=p.panel_digest(), unique=len(labels),
                      distinct_by_stage={k: len(v) for k,v in distinct.items()},
                      repeated=sum(n>1 for n in counts.values()),
                      conflicts=sorted(k for k,v in labels.items() if len(v)>1))


def mask(data, seat, arm, j):
    return sum(p.card(data, seat, arm, j, i) << (4*i) for i in range(4))


def analyze(tables):
    """Each row maps old card index to a 16-bit correctness mask."""
    keys = set(tables["raw"])
    if set(tables) != set(p.ARMS) or any(set(x) != keys for x in tables.values()):
        raise ValueError("unmatched arms")
    def old(arm):
        return {j for j,x in tables[arm].items() if x & 15 == 15}
    eligible = keys - old("raw") - old("repeat")
    intact = old("raw") & old("repeat")
    rows = {}
    for arm, states in tables.items():
        passed = old(arm)
        new = {j for j,x in states.items() if x >> 4 == 4095}
        joint = passed & new
        canonical = {j for j,x in states.items() if x & 0x3333 == 0x3333}
        none = {j for j,x in states.items() if all((x >> (4*i)) & 15 != 15 for i in (1,2,3))}
        rows[arm] = dict(hits=sum(x.bit_count() for x in states.values()),
                         old_hits=sum((x & 15).bit_count() for x in states.values()),
                         masks=states, old=sorted(passed), new=sorted(new), joint=sorted(joint),
                         canonical=sorted(canonical), rescued=sorted(eligible & passed),
                         rescued_joint=sorted(eligible & joint),
                         rescued_no_new=sorted(eligible & passed & none),
                         rescued_canonical=sorted(eligible & canonical), harmed=sorted(intact-passed),
                         new_perfect_counts=[sum((x >> (4*i)) & 15 == 15 for x in states.values())
                                             for i in (1,2,3)])
    focus = set(rows["focus"]["rescued_joint"])
    for row in rows.values():
        other = set(row["rescued_joint"])
        row["vs_focus"] = dict(both=sorted(focus & other), focus_only=sorted(focus-other),
                               other_only=sorted(other-focus), neither=sorted(eligible-focus-other))
    return dict(eligible=sorted(eligible), intact=sorted(intact),
                inconsistent=sorted(old("raw") ^ old("repeat")), arms=rows)


def verdict(roles):
    if any(r["arms"]["focus"]["rescued_joint"] for r in roles.values()):
        return "supports"
    return "refutes" if any(r["eligible"] for r in roles.values()) else "inconclusive"


def summarize(roles, arm):
    """Only repeatable raw losses. Count reused rules separately from blocks."""
    masks = []
    by_rule = defaultdict(list)
    for role in roles.values():
        for j in role["eligible"]:
            mask = role["arms"][arm]["masks"][j]
            masks.append(mask)
            for i,rule in enumerate(role["selected"], 1):
                by_rule[rule].append((mask >> (4*i)) & 15 == 15)
    return dict(blocks=len(masks), hits=sum(m.bit_count() for m in masks),
                old_hits=sum((m & 15).bit_count() for m in masks),
                old=sum(m & 15 == 15 for m in masks),
                trio=sum(m >> 4 == 4095 for m in masks),
                canonical=sum(m & 0x3333 == 0x3333 for m in masks),
                joint=masks.count(65535),
                distinct_pool_indices={j:dict(exposures=len(v), perfect=sum(v))
                                       for j,v in sorted(by_rule.items())})


def score(data, info):
    gates = {name: p.qualify(data, s) for s,name in enumerate(p.SEATS)}
    roles = {}
    for s in p.admitted(data):
        old, new = p.stable(data, s, "base", 24), p.stable(data, s, "acquire", 16)
        indices = old if len(new) >= 3 else []
        tables = {a: {j: mask(data,s,a,j) for j in indices} for a in p.ARMS}
        roles[p.SEATS[s]] = dict(old=old, acquired=new, selected=new[:3] if len(new)>=3 else [],
                                 tested=indices, **analyze(tables))
    return dict(**info, gates=gates, roles=roles, verdict=verdict(roles),
                eligible_totals={a:summarize(roles,a) for a in p.ARMS})


def encoded(report):
    return json.dumps(report, indent=2, sort_keys=True)+"\n"


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else p.HERE/"responses.csv"
    output = encoded(score(*load(path)))
    if len(sys.argv)==1 and output != (p.HERE/"scores.json").read_text():
        raise SystemExit("report mismatch")
    print(output, end="")
