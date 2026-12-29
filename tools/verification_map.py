"""Map direct verification scope by checked aspect."""
import argparse
import json
from pathlib import Path

import yaml

from validate import load_schemas
from evidence_trail import ROOT
from evidence_trail import trace


def report(record_id, root):
    if not (root / "verifications").is_dir():
        raise ValueError("Missing verification directory")
    try:
        aspects = load_schemas(ROOT)["verification"].schema["properties"]["checked"]["items"]["enum"]
    except (KeyError, TypeError) as exc:
        raise ValueError("Expected an inline checked aspect enum in the verification schema") from exc
    if (not isinstance(aspects, list) or not aspects
            or not all(isinstance(a, str) and a.strip() for a in aspects)
            or len(set(aspects)) != len(aspects)):
        raise ValueError("Expected a nonempty list of distinct checked aspect names")
    trail = trace(root, record_id)
    if trail["gaps"]:
        raise ValueError("; ".join(trail["gaps"]))
    groups = {aspect: [] for aspect in aspects}
    for row in trail["verifications"]:
        for aspect in sorted(set(row["checked"])):
            groups[aspect].append({key: row[key] for key in
                                   ("id", "method", "outcome", "pin_status", "verifier")})
    return {
        "result": trail["result"],
        "by_aspect": groups,
        "no_declared_check": [a for a, rows in groups.items() if not rows],
        "no_matching_pin": [a for a, rows in groups.items()
                            if not any(r["pin_status"] == "matches" for r in rows)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record_id")
    parser.add_argument("--root", action="append")
    args = parser.parse_args()
    roots = args.root or []
    if any(not root for root in roots):
        parser.error("expected a nonempty --root (use '.' for the current directory)")
    if len(set(roots)) > 1:
        parser.error("conflicting --root arguments")
    root = Path(roots[0]) if roots else ROOT
    try:
        output = report(args.record_id, root)
        print(json.dumps(output, indent=2, sort_keys=True))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
