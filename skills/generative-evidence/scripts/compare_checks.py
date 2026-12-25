"""Map hypothetical observations to compatible explanations and next actions."""

import argparse
import json
import re
import sys


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,47}", value):
        raise ValueError
    return value


def compare(plan):
    if type(plan) is not dict or set(plan) != {"actions", "checks"}:
        raise ValueError
    actions, checks = plan["actions"], plan["checks"]
    if type(actions) is not dict or not 2 <= len(actions) <= 16:
        raise ValueError
    if type(checks) is not dict or not 1 <= len(checks) <= 16:
        raise ValueError
    for explanation, action in actions.items():
        label(explanation)
        label(action)
    options = set(actions.values())
    report = {}
    for name, predictions in checks.items():
        label(name)
        if type(predictions) is not dict or set(predictions) != set(actions):
            raise ValueError
        branches = {}
        for explanation, outcomes in predictions.items():
            if type(outcomes) is not list or not 1 <= len(outcomes) <= 16:
                raise ValueError
            for outcome in outcomes:
                compatible = branches.setdefault(label(outcome), [])
                if explanation in compatible:
                    raise ValueError
                compatible.append(explanation)
        paths = {}
        for outcome, compatible in branches.items():
            remaining = {actions[h] for h in compatible}
            paths[outcome] = {
                "compatible": sorted(compatible),
                "possible_actions": sorted(remaining),
                "rules_out_actions": sorted(options - remaining),
            }
        report[name] = paths
    return {
        "scope": "Hypothetical valid outcomes only. Missing or unexpected evidence requires review.",
        "checks": report,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?", help="JSON file (default stdin)")
    args = parser.parse_args()
    try:
        if args.plan is None:
            raw = sys.stdin.buffer.read(65537)
        else:
            with open(args.plan, "rb") as stream:
                raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError
        result = compare(json.loads(raw.decode("utf-8"), object_pairs_hook=unique))
    except (OSError, ValueError, RecursionError):
        parser.error("Invalid or unreadable plan. Check the example, labels and input limits.")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
