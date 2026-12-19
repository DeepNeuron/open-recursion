"""Compare result evidence across two snapshots."""
import argparse
import json
from pathlib import Path

import yaml

from validate import load_yaml, record_digest
from evidence_trail import trace


def snapshot(root, rid):
    if not (root / "verifications").is_dir():
        raise ValueError("Missing verification directory")
    trail = trace(root, rid)
    if trail["gaps"]:
        raise ValueError("; ".join(trail["gaps"]))
    rows = {}
    for item in [trail["result"], trail["preregistration"], trail["hypothesis"],
                 *trail["verifications"]]:
        data = load_yaml(root / item["path"])
        rows[item["id"]] = dict(item, digest=record_digest(data), status=data.get("status"))
    return rows, trail["mixed_recorded_outcomes"]


def report(record_id, before, after):
    old, was_mixed = snapshot(before, record_id)
    new, now_mixed = snapshot(after, record_id)
    return {
        "result": record_id,
        "mixed_recorded_outcomes": {"before": was_mixed, "after": now_mixed},
        "changes": [
            {"id": key, "before": old.get(key), "after": new.get(key)}
            for key in sorted(old.keys() | new.keys()) if old.get(key) != new.get(key)
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record_id")
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        output = report(args.record_id, args.before, args.after)
        print(json.dumps(output, indent=2, sort_keys=True))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
