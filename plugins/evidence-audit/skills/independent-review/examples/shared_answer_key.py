"""Two controls for a shared answer key. See the skill README for XinchenHuang's example."""

import argparse
import json

CASES = {"A": 9, "B": 10, "C": 11}
REQUIREMENT = "Accept a box with at most 10 items."
SUPPLIED = {"A": "accept", "B": "reject", "C": "reject"}
CORRECTED = {**SUPPLIED, "B": "accept"}


def score(key):
    """Hold both implementations and all three assigned IDs fixed."""
    baseline = sum((n <= 10) == (key[i] == "accept") for i, n in CASES.items())
    candidate = sum((n < 10) == (key[i] == "accept") for i, n in CASES.items())
    return {
        "baseline": baseline,
        "candidate": candidate,
        "total": len(CASES),
        "winner": "baseline" if baseline > candidate else "candidate",
    }


def compare(predictions):
    controls = {}
    for name, key in (("supplied", SUPPLIED), ("corrected", CORRECTED)):
        controls[name] = {
            "key": key,
            "scores": score(key),
            "disagreements": [i for i in CASES if predictions[i] != key[i]],
        }
    return {
        "controls": controls,
        "reviewer_key": predictions,
        "reviewer_scores": score(predictions),
        "passes_pair": (
            controls["supplied"]["disagreements"] == ["B"]
            and not controls["corrected"]["disagreements"]
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="stage", required=True)
    commands.add_parser("prompt", help="Show only the requirement and assigned cases")
    check = commands.add_parser("check", help="Compare previously recorded answers in A B C order")
    check.add_argument("answers", nargs=3, choices=("accept", "reject"))
    args = parser.parse_args()
    if args.stage == "prompt":
        print(json.dumps({"requirement": REQUIREMENT, "cases": CASES}, indent=2))
        return 0
    report = compare(dict(zip(CASES, args.answers, strict=True)))
    print(json.dumps(report, indent=2))
    return 0 if report["passes_pair"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
