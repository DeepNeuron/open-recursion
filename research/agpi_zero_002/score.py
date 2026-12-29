"""Retrospective scoring. Truth is kept out of the internal proposals."""
import json
import sys
from functools import lru_cache
from statistics import median

from diagnose import HERE, PAIRS, corpus, diagnose, failed, flip, propose, select_probe, trace

sys.path.insert(0, str(HERE.parents[1] / "docs/public-instruments"))
from instruments import Kind, Record, compare_values, reference_review


def verdict(a, b, width, prediction):
    gold = Record("obs", Kind.OBSERVATION, "integer sum prefix", (a+b) % (1 << width))
    pred = Record("pred", Kind.PREDICTION, "candidate prefix", prediction)
    if reference_review([pred, gold], "obs", Kind.OBSERVATION) != "type_match":
        raise ValueError("reference failure")
    result = compare_values(pred, gold)
    if result == "unresolved":
        raise ValueError("unresolved comparison")
    return result == "equal"


def reference():
    table = {}
    for a, b in PAIRS:
        h = 0
        for i in range(4):
            p = ((a >> i) & 1)*2 + ((b >> i) & 1)
            z = ((a+b) >> i) & 1
            if table.setdefault(4*h+p, z) != z:
                raise ValueError("inconsistent reference")
            h = 2*p+z
    return "".join(str(table[i]) for i in range(32))


GOLD = reference()


@lru_cache(maxsize=1024)
def correct(t):
    return {8*a+b for a, b in PAIRS if trace(t, a, b)[0] == a+b}


def delta(t, u):
    was, now = correct(t), correct(u)
    return [len(now-was), len(was-now),
            sum(x != z == y for x, y, z in zip(t, u, GOLD)),
            sum(x == z != y for x, y, z in zip(t, u, GOLD))]


def evaluate(t):
    raw, protected = propose(t)
    toggles = [delta(t, flip(t, k)) for k in range(32)]
    def arm(k):
        u = t if k is None else flip(t, k)
        return [k, len(failed(u)), len(failed(u)-failed(t)), *delta(t, u)]
    end, history = diagnose(t, verdict)
    current = t
    steps = []
    for a, b, width, k in history:
        nxt = current if k is None else flip(current, k)
        steps.append([a, b, width, k, *delta(current, nxt)])
        current = nxt
    if current != end:
        raise ValueError("replay mismatch")
    return dict(initial=[len(correct(t)), len(failed(t)), sum(x!=y for x,y in zip(t,GOLD))],
                raw=arm(raw), protected=arm(protected), toggles=toggles, steps=steps,
                exact=end == GOLD, calls=sum(x[2] for x in steps),
                edits=sum(x[3] is not None for x in steps))


def summary(rows):
    out = {"count": len(rows)}
    for arm in ["raw", "protected"]:
        xs = [r[arm] for r in rows]
        out[arm] = dict(abstain=sum(x[0] is None for x in xs),
                        net_gain=sum(x[3]>x[4] for x in xs),
                        net_loss=sum(x[3]<x[4] for x in xs),
                        any_sum_loss=sum(x[4]>0 for x in xs),
                        any_key_loss=sum(x[6]>0 for x in xs),
                        exact=sum(r["initial"][2]-x[5]+x[6]==0 for r,x in zip(rows,xs)))
    out["all_toggles"] = dict(count=32*len(rows),
        any_sum_loss=sum(x[1]>0 for r in rows for x in r["toggles"]),
        net_gain=sum(x[0]>x[1] for r in rows for x in r["toggles"]))
    out["prefix"] = dict(exact=sum(r["exact"] for r in rows),
        losses=sum(x[5]+x[7] for r in rows for x in r["steps"]),
        edits=sum(r["edits"] for r in rows),
        max_edits=max(r["edits"] for r in rows),
        calls=[f(r["calls"] for r in rows) for f in [min, median, max]])
    return out


def attacks():
    # Stop after the first corrupted reply to measure immediate harm.
    a, b = select_probe(GOLD, set())
    v, keys = trace(GOLD, a, b)
    if not verdict(a,b,1,v%2):
        raise ValueError("control failure")
    wrong = flip(GOLD, keys[0])
    return dict(inverted_first=[a,b,keys[0],*delta(GOLD,wrong)],
                zero=[len(failed("0"*32)),len(correct("0"*32))])


def compute():
    records = {}
    runs = {}
    for name, t in corpus():
        runs[name] = t
        if t not in records:
            records[t] = evaluate(t)
    rows = [records[t] for t in runs.values()]
    return dict(runs=runs, records=records, all=summary(rows),
                incorrect=summary([r for r in rows if r["initial"][2]]),
                unique=summary(list(records.values())), attacks=attacks())


if __name__ == "__main__":
    print(json.dumps(compute(), sort_keys=True, separators=(",",":")))
