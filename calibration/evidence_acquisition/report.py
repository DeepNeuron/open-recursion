"""Recompute quality and acquisition efficiency from every scheduled slot, offline."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from benchmark import ARMS, CASES, HERE, MODELS, STRESS, schedule, score
from collect import strict_object

EXCEPTIONS = ("transport", "timeout", "tool")
USAGE = {"ms", "input_tokens", "cached_input_tokens", "output_tokens"}


def check(row, slot, cases=CASES):
    keys = {"case", "arm", "model", "status", "buy", "answer", "calls"}
    if type(row) is not dict or set(row) != keys:
        raise ValueError("unexpected row fields")
    if (row["model"], row["case"], row["arm"]) != slot:
        raise ValueError("roster mismatch")
    status, calls = row["status"], row["calls"]
    if status not in ("ok", "malformed", "over_budget", *EXCEPTIONS):
        raise ValueError("unknown status")
    if type(calls) is not list or len(calls) not in (1, 2):
        raise ValueError("expected one or two calls")
    if len(calls) == 1 and (status == "ok" or row["buy"]):
        raise ValueError("no second call")
    if status == "over_budget" and len(calls) != 1:
        raise ValueError("over budget purchase must halt")
    if (status == "ok") != (type(row["answer"]) is str) or (
            status != "ok" and row["answer"] is not None):
        raise ValueError("inconsistent answer")
    for i, call in enumerate(calls):
        if type(call) is not dict or any(type(n) is not int or n < 0 for n in call.values()):
            raise ValueError("bad telemetry")
        if set(call) == {"ms"} and i == len(calls) - 1 and status in (*EXCEPTIONS, "malformed"):
            continue
        if set(call) != USAGE or call["cached_input_tokens"] > call["input_tokens"]:
            raise ValueError("inconsistent usage")
    metrics = score(cases[row["case"]], row["buy"], row["answer"])
    if len(calls) == 1:
        metrics["sufficient"] = 0
    return metrics


def totals(rows):
    q = sum(r["quality"] for r in rows)
    summary = {"trials": len(rows), "supported": q,
               "correct": sum(r["correct"] for r in rows),
               "sufficient": sum(r["sufficient"] for r in rows),
               "status": dict(Counter(r["status"] for r in rows))}
    for cost in ("usd", "minutes"):
        total = sum(r[cost] for r in rows)
        summary[cost] = total
        summary["per_" + cost] = round(q / total, 6) if total else None
    calls = [c for r in rows for c in r["calls"]]
    summary["calls"] = len(calls)
    summary["missing_usage"] = sum("input_tokens" not in c for c in calls)
    for field in sorted(USAGE):
        summary[field] = sum(c.get(field, 0) for c in calls)
    return summary


def classify(base, skills):
    if any(s in summary["status"] for summary in (base, skills) for s in EXCEPTIONS):
        return "failed-execution"
    if any(summary[k] == 0 for summary in (base, skills) for k in ("usd", "minutes")):
        return "inconclusive"
    changes = [Fraction(skills["supported"], skills[k]) - Fraction(base["supported"], base[k])
               for k in ("usd", "minutes")]
    if skills["supported"] < base["supported"] or min(changes) < 0:
        return "refutes"
    return "supports" if min(changes) > 0 else "inconclusive"


def evaluate(data, cases=CASES):
    slots = schedule(cases)
    if len(data) != len(slots):
        raise ValueError("incomplete or extra rows")
    rows = [{**row, **check(row, slot, cases)} for row, slot in zip(data, slots)]
    result = {}
    for model in ("pooled", *MODELS):
        subset = [r for r in rows if model == "pooled" or r["model"] == model]
        arms = {a: [r for r in subset if r["arm"] == a] for a in ARMS}
        changes = [b["quality"] - a["quality"] for a, b in zip(*arms.values())]
        result[model] = {a: totals(group) for a, group in arms.items()}
        result[model]["paired"] = dict(wins=changes.count(1), losses=changes.count(-1),
                                       ties=changes.count(0))
    result["outcome"] = classify(*(result["pooled"][a] for a in ARMS))
    return result


def load(path):
    return [json.loads(line, object_pairs_hook=strict_object)
            for line in path.read_text(encoding="utf8").splitlines()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    cases = STRESS if args.stress else CASES
    path = args.ledger or HERE / ("stress.jsonl" if args.stress else "trials.jsonl")
    try:
        print(json.dumps(evaluate(load(path), cases), indent=2))
    except (OSError, TypeError, ValueError, RecursionError) as error:
        parser.error(str(error))
