"""Compare result evidence across two snapshots."""
import argparse
import json
from pathlib import Path

import yaml

from validate import record_digest
from evidence_trail import trace_with_records


def snapshot(root, rid):
    if not (root / "verifications").is_dir():
        raise ValueError("Missing verification directory")
    trail, linked = trace_with_records(root, rid, include_verifications=True)
    if trail["gaps"]:
        raise ValueError("; ".join(trail["gaps"]))
    rows = {rid: trail["result"]}

    def include(item, data):
        rows[item["id"]] = dict(item, digest=record_digest(data), status=data.get("status"))

    include(trail["preregistration"], linked["prereg"])
    include(trail["hypothesis"], linked["hypothesis"])
    for item in trail["verifications"]:
        include(item, linked["verifications"][item["id"]])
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
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args()
    if not args.before or not args.after:
        parser.error("expected nonempty snapshot paths (use '.' for the current directory)")
    try:
        output = report(args.record_id, Path(args.before), Path(args.after))
        print(json.dumps(output, indent=2, sort_keys=True))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
