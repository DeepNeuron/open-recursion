"""Finite two-stage admissibility. Results are conditional on the supplied model."""
import argparse
import json
from pathlib import Path

CASES = Path(__file__).with_name("cases.json")


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate name {key!r}")
        result[key] = value
    return result


def _names(values):
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError("expected a list of nonblank state names")
    return set(values)


def _relation(rows, targets):
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty list of relation rows")
    pairs = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("expected [state, successors]")
        name, values = row
        _names([name])
        branches = _names(values)
        if not branches <= targets:
            raise ValueError("undeclared successor")
        pairs.append((name, branches))
    return _unique(pairs)


def _preimage(edges, good):
    """Require a nonempty set of successors, all of which must be good."""
    return {x for x, ys in edges.items() if ys and ys <= good}


def _witness(start, first, second, good_mid, goal):
    if not first[start]:
        return {"reason": "missing continuation", "path": [start]}
    mid = min(first[start] - good_mid)
    if not second[mid]:
        return {"reason": "missing continuation", "path": [start, mid]}
    return {"reason": "target false", "path": [start, mid, min(second[mid] - goal)]}


def assess(*, evidence, premise, first, second, outcomes, goal):
    """The caller supplies evidence-compatible worlds, P, two relations and Q."""
    end, q = _names(outcomes), _names(goal)
    if not end or not q <= end:
        raise ValueError("invalid outcome space or goal")
    next_step = _relation(second, end)
    start = _relation(first, next_step.keys())
    e, p = _names(evidence), _names(premise)
    universe = set(start)
    if not (e | p) <= universe:
        raise ValueError("undeclared source")
    mid = _preimage(next_step, q)
    safe = _preimage(start, mid)
    witness = None
    if not e:
        grade = "empty_evidence"
    elif not e <= p:
        grade = "premise_unproved"
        witness = {"reason": "premise false", "path": [min(e - p)]}
    elif not e <= safe:
        grade = "blocked"
        witness = _witness(min(e - safe), start, next_step, mid, q)
    elif not p <= safe:
        grade = "evidence_only"
        witness = _witness(min(p - safe), start, next_step, mid, q)
    elif safe == universe:
        grade = "background"
    else:
        grade = "transfers"
        witness = _witness(min(universe - safe), start, next_step, mid, q)

    return {
        "grade": grade,
        "direct": bool(e) and e <= safe,
        "via_premise": grade in {"background", "transfers"},
        "safe_sources": sorted(safe),
        "weakest_refinement": sorted(p & safe) if grade == "evidence_only" else None,
        "witness": witness,
    }


def load_cases(path):
    rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    return _unique((row["id"], row) for row in rows)


def evaluate(row):
    return assess(**{k: v for k, v in row.items() if k not in ("id", "expected")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=CASES)
    args = parser.parse_args()
    rows = load_cases(args.path)
    reports = {key: evaluate(row) for key, row in rows.items()}
    print(json.dumps(reports, indent=2))
    return int(any(r["grade"] != rows[key].get("expected", r["grade"]) for key, r in reports.items()))


if __name__ == "__main__":
    raise SystemExit(main())
