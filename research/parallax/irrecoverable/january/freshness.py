"""Presentation checks for the January fixture. All trust enters via the verifier."""
from pathlib import Path

from . import suite

VECTORS = Path(__file__).with_name("freshness.json")
STREAM = "task-7/commit-reader/r1"
CUT = 2


def cases():
    for v in suite.load(VECTORS):
        for a, b in suite.EPOCHS:
            presentation = {"batches": v["issued"]}
            if v.get("claim"):
                presentation["claimed_head"] = {"stream": STREAM, "cut": CUT, "batches": v["issued"]}
            case = {
                "epochs": {"A": a, "B": b},
                "presentation": presentation,
                "verifier": {"stream": STREAM, "cut": CUT,
                             "retained": v["retained"], "head": v["head"]},
            }
            yield f"freshness/{v['id']}/{a}-{b}", case, (v["atIssue"], v["current"])


def result(at_issue, current):
    return {"stream": STREAM, "as_of": f"cut-{CUT}", "at_issue": at_issue, "current": current,
            "scope": {s: "latest application" if current == s else "unknown" for s in "AB"}}


def expected():
    return suite.unique((key, result(*labels)) for key, _, labels in cases())


def _validate(batches):
    if not isinstance(batches, list) or not all(
        isinstance(batch, str) and batch and set(batch) <= {"A", "B"} for batch in batches
    ):
        raise ValueError("expected a list of nonempty A/B batches")


def _extends(log, earlier):
    return log[:len(earlier)] == earlier


def reference(case):
    """Check one trusted issuance against independent, read-local verifier state."""
    from research.parallax.irrecoverable import fork

    ctx = case["verifier"]
    if ctx["stream"] != STREAM or type(ctx["cut"]) is not int or ctx["cut"] != CUT:
        raise ValueError("unexpected fixture query")
    issued = case["presentation"]["batches"]
    retained, head = ctx["retained"], ctx["head"]
    _validate(issued)
    _validate(retained)
    if not issued:
        raise ValueError("empty issuance")
    sides = fork.fork(case["epochs"]["A"], case["epochs"]["B"])

    def replay(batches):
        steps = ({"read": 1, "closed": False, "answers": [(1, x) for x in batch]}
                 for batch in batches)
        receipt = list(suite.issue(sides, steps))[-1]
        if receipt.evidence_state == "conflicting reads":
            return "conflict"
        winner, = (f.lineage for f in receipt.findings if f.scope == "latest application")
        return winner

    historical = replay(issued)
    # An exact checkpoint must extend both prefixes, including delivery boundaries.
    if head is not None and head["stream"] == ctx["stream"] and (
        type(head["cut"]) is int and head["cut"] == ctx["cut"]
    ):
        log = head["batches"]
        _validate(log)
        if not (_extends(log, issued) and _extends(log, retained)):
            return result(historical, "inconsistent")
        return result(historical, replay(log))

    if not (_extends(issued, retained) or _extends(retained, issued)):
        return result(historical, "inconsistent")
    # A contradiction survives all append-only continuations. Agreement need not.
    known = replay(max(issued, retained, key=len))
    return result(historical, "conflict" if known == "conflict" else "unestablished")


def compare(actual):
    def diagnose(want, got):
        if got == want:
            return None
        fields = [k for k in want if not isinstance(got, dict) or got.get(k) != want[k]]
        return {"expected": want, "actual": got, "differing_fields": fields or ["extra fields"]}

    return suite.compare_rows(actual, expected(), diagnose)
