"""Check a conjunction of typed fields on a single final record, offline."""

import argparse
import json
from pathlib import Path
import sys


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def load(stream):
    raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def identifier(value):
    if type(value) is not str or not value or value.strip() != value:
        raise ValueError
    value.encode("utf-8")


def keys(obj, *names):
    if type(obj) is not dict or set(obj) != set(names):
        raise ValueError


def check_scope(scope):
    keys(scope, "entity", "revision", "run")
    for value in scope.values():
        identifier(value)


def check_fields(fields):
    if type(fields) is not dict:
        raise ValueError
    for key, value in fields.items():
        identifier(key)
        if type(value) not in (str, int, bool):
            raise ValueError
        if type(value) is str:
            value.encode("utf-8")


def classify(finals, expected):
    if not finals:
        return "missing_final"
    if len(finals) != 1:
        return "ambiguous_final"
    _, fields = finals[0]
    if not expected.keys() <= fields.keys():
        return "incomplete_final"
    # Python considers True == 1. Require the type to match as well.
    for key, value in expected.items():
        if type(fields[key]) is not type(value) or fields[key] != value:
            return "mismatch"
    return "matched"


def compare(claim, events, attempt):
    keys(claim, "scope", "expect")
    check_scope(claim["scope"])
    check_fields(claim["expect"])
    if not claim["expect"] or type(events) is not list:
        raise ValueError
    groups = {}
    if attempt is not None:
        identifier(attempt)
        groups[attempt] = []
    for index, event in enumerate(events, 1):
        keys(event, "scope", "attempt", "phase", "fields")
        check_scope(event["scope"])
        identifier(event["attempt"])
        check_fields(event["fields"])
        if event["phase"] not in ("progress", "final"):
            raise ValueError
        if event["scope"] != claim["scope"]:
            continue
        if attempt is not None and event["attempt"] != attempt:
            continue
        finals = groups.setdefault(event["attempt"], [])
        if event["phase"] == "final":
            finals.append((index, event["fields"]))

    # Inspect every final before issuing any match, even if duplicates agree.
    checks = []
    for finals in groups.values():
        checks.append({"final_rows": [i for i, _ in finals],
                       "result": classify(finals, claim["expect"])})
    outcomes = {check["result"] for check in checks}
    if "matched" in outcomes:
        result = "matched"
    elif outcomes == {"mismatch"}:
        result = "mismatch"
    else:
        result = "unresolved"
    return {"result": result, "mode": "any" if attempt is None else "specific",
            "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("claim", type=Path)
    parser.add_argument("events", type=Path, nargs="?", help="JSON array (default stdin)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--attempt", help="exact attempt ID")
    group.add_argument("--any-attempt", action="store_true", help="one qualifying attempt suffices")
    args = parser.parse_args()
    try:
        with args.claim.open("rb") as stream:
            claim = load(stream)
        if args.events is None:
            events = load(sys.stdin.buffer)
        else:
            with args.events.open("rb") as stream:
                events = load(stream)
        report = compare(claim, events, args.attempt)
    except (OSError, ValueError, RecursionError):
        parser.error("Invalid or unreadable input. Check the schema, IDs and size limits.")
    print(json.dumps(report, sort_keys=True))
    return 0 if report["result"] == "matched" else 1


if __name__ == "__main__":
    sys.exit(main())
