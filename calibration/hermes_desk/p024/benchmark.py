"""Replay recorded proposals and compare direct synthesis with symbolic reuse."""
import argparse
from collections import Counter
from fractions import Fraction
import json

from . import lab, protocol as p


def check():
    """Test every legal expression against physical forecasts in both pin orders."""
    bank, rates = {}, {}
    for case in lab.CASES:
        sets = []
        for order in lab.ORDERS:
            good = [lab.evaluate(case, order, expr)["truth_table"]
                    for expr in lab.designs(case) if lab.evaluate(case, order, expr)["complete"]]
            sets.append(Counter(good))
        if sets[0] != sets[1] or bool(sets[0]) != (case not in lab.SEALED):
            raise ValueError("Wrong control or rewiring")
        n = sum(sets[0].values())
        bank[case] = dict(valid=n, total=len(lab.designs(case)), observables=len(sets[0]))
        if case in lab.TRANSFER:
            rates[case] = Fraction(n, len(lab.designs(case)))
    return dict(bank=bank, random_paired=str(len(p.SEATS) * sum(v*v for v in rates.values())),
                exhaustive_paired=len(p.SEATS) * len(lab.TRANSFER))


def grade(case, order, expr):
    if expr == "NONE" or expr is None:
        return dict(expr=expr, complete=False, separated=0, actual=False)
    result = lab.evaluate(case, order, expr)
    return dict(expr=expr, actual=len(set(result["forecasts"].values())) == 2, **result)


def summarize(rows):
    total = Counter()
    roles = {}
    tables = set()
    for role in p.SEATS:
        stats = Counter()
        for case in lab.TRANSFER:
            pair = [rows[case][order][role] for order in lab.ORDERS]
            stats["paired"] += all(x["complete"] for x in pair)
            for row in pair:
                stats["false_none"] += row["expr"] == "NONE"
                stats["abstain"] += row["expr"] is None
                for k in ("complete", "separated", "actual"):
                    stats[k] += row[k]
                if row["complete"]:
                    tables.add(row["truth_table"])
        for case in lab.SEALED:
            decisions = [rows[case][o][role]["expr"] == "NONE" for o in lab.ORDERS]
            stats["sealed"] += sum(decisions)
            stats["sealed_pairs"] += all(decisions)
        stats["all_sealed"] = int(stats["sealed_pairs"] == len(lab.SEALED))
        roles[role] = dict(stats)
        total.update(stats)
    return dict(total=dict(total), roles=roles, distinct_complete_tables=len(tables))


def decode(history, arm):
    """An explicit extra algorithm, scored separately from the live calls."""
    book = {s: p.archive(history, s, arm) for s in p.SEATS}
    hits, pairs = 0, 0
    for case in lab.TRANSFER:
        for role in p.SEATS:
            count = 0
            for order in lab.ORDERS:
                expr = p.compile_rule(case, order, book[role])
                if expr is not None:
                    if not lab.evaluate(case, order, expr)["complete"]:
                        raise ValueError("Unsound transfer")
                    count += 1
            hits += count
            pairs += count == len(lab.ORDERS)
    return dict(complete=hits, paired=pairs)


def snapshot(history):
    accepted = [lab.evaluate(c, "native", e) for _, c, e in history
                if lab.evaluate(c, "native", e)["complete"]]
    return dict(proposals=len(history), accepted=len(accepted),
                distinct_complete_tables=len({r["truth_table"] for r in accepted}),
                rules=p.archive(history, None, "shared"),
                private={s: list(p.archive(history, s, "private")) for s in p.SEATS},
                decoder={a: decode(history, a) for a in ("private", "shared")})


def score(path=p.HERE / "calls.jsonl"):
    baseline = check()
    history, tests, usage = p.replay(path)
    stages = [snapshot(history[:len(p.SEATS)*len(lab.ROUND1)]), snapshot(history)]
    arms = {}
    for arm in p.ARMS:
        rows = {case: {order: {s: grade(case, order, tests[s, case, order, arm])
                              for s in p.SEATS} for order in lab.ORDERS}
                for case in lab.TRANSFER | lab.SEALED}
        arms[arm] = dict(rows=rows, **summarize(rows))
    shared = arms["shared"]["total"]
    ok = shared["all_sealed"] > 0 and all(shared["paired"] > arms[a]["total"]["paired"]
                                         for a in p.ARMS if a != "shared")
    return dict(outcome="supports" if ok else "refutes", usage=usage, calibration=history,
                stages=stages, arms=arms, baseline=baseline)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))
