"""Replay committed maps. Forecast without giving the solver the detector key."""
import argparse
import json
from collections import Counter

from . import protocol as p
from . import structures as lab


def check():
    for c in lab.CASES:
        ref = set(lab.solutions(c, "native"))
        expected = 1 if c in lab.UNIQUE else 2 if c in ("fork", "split") else 0
        if len(ref) != expected:
            raise ValueError("Bad solution count")
        for o in lab.ORDERS:
            if {lab.physical(s, o) for s in lab.solutions(c, o)} != ref:
                raise ValueError("Relabeling changed the problem")
        if c in lab.UNIQUE:
            clean = lab.measurements(c)
            if lab.forecast(c, next(iter(ref))) != clean or lab.fault(c) == clean:
                raise ValueError("Bad detector fixture")


def trial(case, order, answer):
    solutions = lab.solutions(case, order)
    target = ("NONE" if not solutions else "MANY" if len(solutions) > 1 else solutions[0])
    row = dict(answer=answer, correct=answer == target, valid=answer in solutions)
    if case not in lab.UNIQUE:
        return row
    predicted = ()
    if answer not in ("NONE", "MANY"):
        predicted = lab.forecast(case, lab.physical(answer, order))
    clean = lab.measurements(case)
    row.update(prediction=predicted, bits=sum(x == y for x, y in zip(predicted, clean)),
               fault_bits=sum(x == y for x, y in zip(predicted, lab.fault(case))),
               exact=predicted == clean, hit=answer == target and predicted == clean)
    return row


def summarize(rows, cases=lab.UNIQUE, seats=p.SEATS):
    s = Counter()
    for c in cases:
        for seat in seats:
            pair = [rows[c][o][seat] for o in lab.ORDERS]
            s["paired"] += all(r["hit"] for r in pair)
            s["pairs"] += 1
            for row in pair:
                s["trials"] += 1
                for k in ("hit", "bits", "fault_bits", "exact", "repair", "lost"):
                    s[k] += row[k]
                s["missing"] += not row["prediction"]
                s["false_exact"] += row["exact"] and not row["valid"]
    return dict(s)


def score(path=p.HERE / "calls.jsonl"):
    check()
    answers, usage = p.replay(path)
    arms = {}
    for stage in ("draft", *p.ARMS):
        rows = {c: {o: {} for o in lab.ORDERS} for c in lab.CASES}
        for (c, o, agent), record in answers.items():
            row = trial(c, o, record[stage])
            if c in lab.UNIQUE:
                initial = record["draft"] in lab.solutions(c, o)
                row.update(repair=not initial and row["hit"], lost=initial and not row["hit"])
            rows[c][o][agent] = row
        controls = {}
        for c in lab.CASES:
            if c not in lab.UNIQUE:
                items = [r for group in rows[c].values() for r in group.values()]
                controls[c] = dict(correct=sum(r["correct"] for r in items),
                                   valid=sum(r["valid"] for r in items),
                                   actions=Counter(r["answer"] if r["answer"] in ("NONE", "MANY")
                                                   else "MAP" for r in items))
        arms[stage] = dict(rows=rows, total=summarize(rows), controls=controls,
                           roles={s: summarize(rows, seats=[s]) for s in p.SEATS},
                           monoids=summarize(rows, lab.UNIQUE[:3]),
                           diagrams=summarize(rows, lab.UNIQUE[3:]))
    w = arms["witness"]
    success = (w["total"]["paired"] > arms["review"]["total"]["paired"] and
               w["monoids"]["paired"] > 0 and w["diagrams"]["paired"] > 0)
    return dict(outcome="supports" if success else "refutes", usage=usage, arms=arms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))
