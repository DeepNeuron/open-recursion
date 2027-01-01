"""Offline conformance for the A2A #2670 January cases."""
import argparse
import json
from copy import deepcopy
from pathlib import Path

VECTORS = Path(__file__).with_name("vectors.json")
EPOCHS = ((3, 8), (8, 3), (5, 5))
SOURCE = "task-7/commit-reader"
REASONS = {
    "closed": "unrecoverable within declared interface",
    "silent": "availability unknown",
    "conflict": "conflicting reads",
    "stale": "no matching selection",
    "A": "selected at this read",
    "B": "selected at this read",
}


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key {key!r}")
        obj[key] = value
    return obj


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                      parse_constant=reject_constant)


def cases():
    for vector in load(VECTORS):
        for a, b in EPOCHS:
            key = f"{vector['family']}/{vector['variant']}/{a}-{b}"
            steps = [{k: step[k] for k in ("read", "closed", "answers")}
                     for step in vector["steps"]]
            inputs = {
                "epochs": {"A": a, "B": b}, "required_source": SOURCE,
                "outcomes": {s: {"status": "COMPLETED", "searches": 3} for s in "AB"},
                "steps": steps,
            }
            yield key, inputs, [s["expect"] for s in vector["steps"]]


def expected():
    """Expand the published answers without importing the implementation."""
    outputs = {}
    for key, case, labels in cases():
        receipts = []
        for step, label in zip(case["steps"], labels, strict=True):
            receipts.append({
                "read_id": f"r{step['read']}",
                "required_source": SOURCE,
                "reason": REASONS[label],
                "scope": {s: "latest application" if s == label else "unknown"
                          for s in "AB"},
            })
        outputs[key] = {"outcomes": case["outcomes"], "receipts": receipts}
    return outputs


def issue(sides, steps):
    """Issue before consuming the next batch. Each trace starts with empty evidence."""
    from research.parallax.irrecoverable import fork

    by_name = {b.lineage: b for b in sides}
    evidence = {}
    for step in steps:
        read_id = f"r{step['read']}"
        bucket = evidence.setdefault(read_id, [])
        bucket.extend(fork.selection(by_name[name], f"r{at}") for at, name in step["answers"])
        # assess freezes the observations in a tuple for each receipt.
        yield fork.assess(sides, read_id, bucket, closed=step["closed"])


def reference(case):
    """Run the existing fork fixture, projecting receipts only after the trace."""
    from dataclasses import asdict

    from playground.parallax.live.retry_lineage import restore
    from playground.parallax.live.retry_scope import COMPLETED
    from research.parallax.irrecoverable import fork

    sides = fork.fork(case["epochs"]["A"], case["epochs"]["B"])
    outcomes = {}
    for branch in sides:
        checkpoint = restore(fork.TASK, branch.saved, branch.head)
        outcomes[branch.lineage] = asdict(checkpoint.advance("retry", COMPLETED).total())
    history = list(issue(sides, case["steps"]))
    return {
        "outcomes": outcomes,
        "receipts": [
            {"read_id": r.read_id, "required_source": r.required_source,
             "reason": r.evidence_state, "scope": {f.lineage: f.scope for f in r.findings}}
            for r in history
        ],
    }


def first_difference(expected_row, actual_row):
    """One-based receipt position, including a missing or extra receipt."""
    if not isinstance(actual_row, dict) or not isinstance(actual_row.get("receipts"), list):
        return 1
    left, right = expected_row["receipts"], actual_row["receipts"]
    for index, (a, b) in enumerate(zip(left, right), 1):
        if a != b:
            return index
    if len(left) != len(right):
        return min(len(left), len(right)) + 1
    return None  # Only the envelope or outcomes differ.


def difference(want, got):
    if json.dumps(want, sort_keys=True) == json.dumps(got, sort_keys=True):
        return None
    return {"expected": want, "actual": deepcopy(got),
            "first_differing_receipt": first_difference(want, got)}


def probe(start):
    """Withhold future batches and check the entire visible history after each delivery."""
    gold = expected()
    matches, disagreements = [], {}
    for key, case, _ in cases():
        steps = case.pop("steps")
        deliver = start(case)
        for index, step in enumerate(steps, 1):
            want = {**gold[key], "receipts": gold[key]["receipts"][:index]}
            mismatch = difference(want, deliver(deepcopy(step)))
            if mismatch is not None:
                disagreements[key] = {"after_step": index, **mismatch}
                break
        else:
            matches.append(key)
    return {"matches": sorted(matches), "disagreements": disagreements}


def compare(actual):
    return compare_rows(actual, expected(), difference)


def compare_rows(actual, gold, diagnose):
    if not isinstance(actual, dict):
        raise ValueError("expected an object keyed by trace ID")
    matches, disagreements = [], {}
    for key in sorted(gold.keys() | actual.keys()):
        if key not in gold:
            disagreements[key] = {"unexpected": actual[key]}
        elif key not in actual:
            disagreements[key] = {"missing": True, "expected": gold[key]}
        elif mismatch := diagnose(gold[key], actual[key]):
            disagreements[key] = mismatch
        else:
            matches.append(key)
    return {"matches": matches, "disagreements": disagreements}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freshness", action="store_true", help="test standalone presentations")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inputs", action="store_true", help="export inputs without expected grades")
    mode.add_argument("--reference", action="store_true", help="emit example client output")
    mode.add_argument("--compare", type=Path, help="score a JSON file of client outputs")
    args = parser.parse_args()
    get_cases, run, score = cases, reference, compare
    if args.freshness:
        from . import freshness
        get_cases, run, score = freshness.cases, freshness.reference, freshness.compare
    try:
        inputs = unique((key, case) for key, case, _ in get_cases())
        if args.inputs:
            print(json.dumps(inputs, indent=2))
            return 0
        actual = (load(args.compare) if args.compare else
                  {key: run(case) for key, case in inputs.items()})
        if args.reference:
            print(json.dumps(actual, indent=2))
            return 0
        report = score(actual)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["disagreements"]))


if __name__ == "__main__":
    raise SystemExit(main())
