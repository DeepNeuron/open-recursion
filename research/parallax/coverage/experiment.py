"""PARALLAX-056. A bounded execution witness and an independent finite search."""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())


def receipts(kind, x, y, skill):
    return skill(x, y) if kind == "receipt" else x + y


def inventory(kind, x, y, skill):
    if kind == "inventory":
        return skill(x, y)
    return sum((x, y))


def exact(answer, gold):
    return type(answer) is int and answer == gold


def execute(agent, cases=CASES, *, fault=False):
    """Only the harness receives the case ID, gold and routing label."""
    rows = []
    activated = []
    for case, kind, x, y, gold, intended in cases:
        events = []

        def skill(a, b):
            events.append((a, b))
            return sum([a, b]) + int(fault)

        answer = agent(kind, x, y, skill)
        if events not in ([], [(x, y)]):
            raise ValueError("expected at most one call with the original operands")
        activated.append(bool(events))
        rows.append((case, intended, answer, int(exact(answer, gold))))
    return rows, tuple(activated)


def public(run):
    rows, calls = run
    return {"rows": rows, "calls": sum(calls)}


def consistent(total, known):
    """All completions under the single-call contract. None is missing."""
    if type(total) is not int or any(b is not None and type(b) is not bool for b in known):
        raise ValueError("invalid evidence")
    left = total - known.count(True)
    if not 0 <= left <= known.count(None):
        raise ValueError("contradictory total")
    replacement = bool(left) if left in (0, known.count(None)) else None
    return tuple(replacement if b is None else b for b in known)


def sweep(n):
    """Group traces by retained evidence, without consulting either policy."""
    worlds = range(1 << n)
    by_seen = {}
    for mask in worlds:
        plain = set()
        counted = Counter()
        for trace in worlds:
            seen = mask & trace
            plain.add(seen)
            counted[seen, trace.bit_count()] += 1
        # Number of groups, largest ambiguity, number of unique traces.
        profile = (len(plain), len(counted), max(counted.values()),
                   sum(v == 1 for v in counted.values()))
        slot = by_seen.setdefault(mask.bit_count(), {"masks": 0, "profile": profile})
        if slot["profile"] != profile:
            raise AssertionError("positions changed profile at fixed mask size")
        slot["masks"] += 1
    return by_seen


def report():
    a, b = (execute(agent) for agent in (receipts, inventory))
    labels = tuple(row[1] for row in a[0])
    if public(a) != public(b) or a[1] != labels or any(x == y for x, y in zip(a[1], b[1], strict=True)):
        raise AssertionError("paired prediction failed")
    if len(labels) != 10 or sum(labels) != 5 or sum(r[3] for r in a[0]) != 10:
        raise AssertionError("unexpected panel or answers")
    policies = {}
    for name, agent, run in (("A", receipts, a), ("B", inventory, b)):
        fault_rows, fault_calls = execute(agent, fault=True)
        changed = tuple(x[2] != y[2] for x, y in zip(run[0], fault_rows, strict=True))
        if changed != run[1] or fault_calls != run[1]:
            raise AssertionError("fault failed to localize calls")
        policies[name] = {
            "called_on": [r[0] for r, call in zip(run[0], run[1], strict=True) if call],
            "routing_correct": sum(t == y for t, y in zip(run[1], labels, strict=True)),
            "fault_scores": [r[3] for r in fault_rows],
        }
    # Compare to every possible five-call policy, indexed by distance from A.
    target = sum(int(bit) << i for i, bit in enumerate(labels))
    distances = Counter((trace ^ target).bit_count() for trace in range(1 << len(labels))
                        if trace.bit_count() == sum(labels))
    return {"shared": public(a), "policies": policies, "five_call_distances": dict(sorted(distances.items())),
            "masks_by_observed": sweep(len(labels))}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
