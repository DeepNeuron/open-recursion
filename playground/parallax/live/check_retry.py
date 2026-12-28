"""Check A2A #2670 usage examples or the separate local retry-scope pairs."""
import argparse
import json
from pathlib import Path

CONTROLS = Path(__file__).with_name("retry_history.json")


def _identity(step):
    """Both fields are opaque strings within one trusted task namespace."""
    pair = (step.get("task_id"), step.get("idempotency_key"))
    if all(isinstance(value, str) and value.strip() for value in pair):
        return pair
    return None


def assess(steps, *, history_available=False):
    """Keep the surviving report and only prior reports for its task and key."""
    if not steps:
        return _summarize([], history_available)
    target = _identity(steps[-1])
    prior = []
    if target is not None:
        prior = [step for step in steps[:-1] if _identity(step) == target]
    # A filtered history cannot establish either count, even if it starts with apply.
    intact = target is not None and len(prior) == len(steps) - 1
    return _summarize(prior + [steps[-1]], history_available, intact=intact)


def _summarize(steps, history_available, *, intact=True):
    if type(history_available) is not bool:
        raise ValueError("Declare history availability as a boolean.")
    counted = intact and history_available and bool(steps) and steps[0].get("op") == "apply"
    totals = {}
    missing = 0
    crashed = False
    for step in steps:
        report = step.get("usage")
        if report is None:
            missing += 1
            crashed |= step.get("crashed") is True
            continue
        for unit, count in report.items():
            if type(count) is not int or count < 0:
                raise ValueError("This example expects nonnegative integer counts.")
            totals[unit] = totals.get(unit, 0) + count
    if not counted:
        history = "unavailable"
    elif missing:
        history = "crashed-attempt-recorded" if crashed else "missing-report-recorded"
    else:
        history = "complete"
    return dict(reported=totals, history=history, attempts=len(steps) if counted else None,
                unreported=missing if counted else None,
                interpretation="exact" if history == "complete" else "lower bound")


def check(path):
    """The upstream retry examples supply full step lists and expected usage sums."""
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    if not cases:
        raise ValueError("No retry cases.")
    for case in cases:
        steps = case["steps"]
        available = case.get("history_available", True)
        # Chamudu's unscoped examples supply one complete list per case.
        if any("task_id" in step or "idempotency_key" in step for step in steps):
            audit = assess(steps, history_available=available)
        else:
            audit = _summarize(steps, available)
        if audit["reported"] != case["result"]["usage"] or audit["history"] != "complete":
            raise ValueError(f"Inspect usage for {case['name']}")
    print(f"{len(cases)} usage totals matched. No task status or protocol conformance checked.")


def check_controls():
    """Carry the history grade alongside the total in every printed row."""
    for case in json.loads(CONTROLS.read_text(encoding="utf-8"))["cases"]:
        row = assess(case["steps"], history_available=case["history_available"])
        if row != case["expected"]:
            raise ValueError(f"Unexpected grade for {case['name']}: {row}")
        qualifier = "exactly" if row["interpretation"] == "exact" else "at least"
        attempts = row["attempts"] if row["attempts"] is not None else "unknown"
        missing = row["unreported"] if row["unreported"] is not None else "unknown"
        print(f"{case['name']} | searches: {qualifier} {row['reported']['search']} | "
              f"history: {row['history']} | attempts: {attempts} | missing reports: {missing}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--revocation", action="store_true", help="Race execution and cancellation")
    mode.add_argument("--coordination", action="store_true", help="Check a two-store retry")
    mode.add_argument("--atomic", action="store_true", help="Race local SQLite retry writes")
    mode.add_argument("--scope", action="store_true", help="Compare local retry-scope pairs only")
    mode.add_argument("--restarts", action="store_true", help="Check repeated local restores")
    mode.add_argument("--lineage", action="store_true", help="Check task and checkpoint identity")
    mode.add_argument("--freshness", action="store_true", help="Check joint rollback evidence")
    mode.add_argument("vectors", type=Path, nargs="?", help="Optional upstream retry.json")
    args = parser.parse_args()
    if args.freshness:
        if __package__:
            from .retry_freshness import check_freshness
        else:
            from retry_freshness import check_freshness

        check_freshness()
    elif args.lineage:
        if __package__:
            from .retry_lineage import check_lineage
        else:
            from retry_lineage import check_lineage

        check_lineage()
    elif args.restarts:
        if __package__:
            from .retry_restart import check_restarts
        else:
            from retry_restart import check_restarts

        check_restarts()
    elif args.scope:
        if __package__:
            from .retry_scope import check_scope
        else:
            from retry_scope import check_scope

        check_scope()
    elif args.atomic:
        if __package__:
            from .retry_atomic import check_atomic
        else:
            from retry_atomic import check_atomic

        check_atomic()
    elif args.coordination:
        if __package__:
            from .retry_coordination import check_coordination
        else:
            from retry_coordination import check_coordination

        check_coordination()
    elif args.revocation:
        if __package__:
            from .retry_revocation import check_revocation
        else:
            from retry_revocation import check_revocation

        check_revocation()
    else:
        if args.vectors is not None:
            check(args.vectors)
        check_controls()
