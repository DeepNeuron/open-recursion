"""PARALLAX-012. Derive the review queue from immutable, ordered council events."""
from collections import defaultdict

TRANSITIONS = {"resolve": {"basis"}, "accept_risk": {"scope"}, "reopen": set()}
DETAILS = {"severity", "evidence", "correction"}
SEVERITIES = ("unspecified", "low", "medium", "high", "critical")


class Conflict(ValueError):
    pass


def task(history, event):
    """All targets point strictly backwards to a single challenge."""
    while event["type"] != "challenge":
        event = history[event["target"] - 1]
    return event["id"]


def review(history):
    """Each transition has a durable cause, including an automatic return to review."""
    cases = {}
    pinned = defaultdict(set)
    for e in history:
        kind, ref = e["type"], e.get("target")
        if kind == "dissent":
            cases[e["id"]] = {
                "id": e["id"], "task": task(history, e), "target": ref,
                "objector": e["author"], "producer": history[ref - 1]["author"],
                "severity": e.get("severity", "unspecified"), "evidence": e.get("evidence"),
                "correction": e.get("correction"), "status": "open",
                "basis": None, "timeline": [e["id"]], "since": e["id"],
            }
        elif kind == "response" and ref in cases:
            cases[ref]["timeline"].append(e["id"])
        elif kind in TRANSITIONS:
            case = cases[ref]
            if case["basis"] is not None:
                pinned[case["basis"]].discard(ref)
            if kind == "resolve":
                pinned[e["basis"]].add(ref)
            status = {"resolve": "resolved", "accept_risk": "risk_accepted", "reopen": "open"}[kind]
            case.update(status=status, basis=e.get("basis"), since=e["id"])
            case["timeline"].append(e["id"])
        elif kind == "revision":
            # The revision itself is the durable cause. No synthetic author or second write.
            for case_id in pinned.pop(ref, ()):
                case = cases[case_id]
                case.update(status="open", basis=None, since=e["id"])
                case["timeline"].append(e["id"])
    return cases


def validate_dissent(event, parent, history, lookup):
    if event.get("severity", "unspecified") not in SEVERITIES:
        raise ValueError("Unknown severity.")
    if event.get("evidence") is not None:
        source = lookup(event["evidence"])
        if source["type"] not in ("evidence", "revision") or task(history, source) != task(history, parent):
            raise ValueError("Cite evidence for the same challenge.")


def validate_transition(event, parent, history, lookup, name, kind):
    if parent["type"] != "dissent":
        raise ValueError("Target the original objection.")
    case = review(history)[parent["id"]]
    if event["type"] == "reopen":
        if case["status"] == "open":
            raise Conflict("Already open.")
        return
    if kind != "human" or name in (case["objector"], case["producer"]):
        raise PermissionError("A human other than the objector and disputed author must review.")
    if case["status"] != "open":
        raise Conflict("Reopen before recording another outcome.")
    if event["type"] == "accept_risk":
        return  # The authenticated human owns the stated scope.
    basis = lookup(event["basis"])
    if basis["type"] not in ("evidence", "revision") or task(history, basis) != case["task"]:
        raise ValueError("Closure needs evidence for the same challenge.")
    if basis["author"] == name:
        raise PermissionError("A reviewer cannot certify their own evidence.")
    if basis["id"] < case["since"] or any(
            e["type"] == "revision" and e["target"] == basis["id"] for e in history):
        raise Conflict("Cite current evidence from this review cycle.")
