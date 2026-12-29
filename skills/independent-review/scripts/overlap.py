"""Find repeated references in an Open Recursion evidence trail, offline."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys


def unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"expected nonblank {field}")
    return value


def compare(trail):
    if not isinstance(trail, dict) or not isinstance(trail.get("result"), dict):
        raise ValueError("expected an evidence trail with a result")
    result_id = require_text(trail["result"].get("id"), "result.id")
    rows = trail.get("verifications")
    gaps = trail.get("gaps")
    if not isinstance(rows, list) or not isinstance(gaps, list):
        raise ValueError("expected verifications and gaps arrays")

    groups = defaultdict(list)
    ids = set()
    uncited = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("evidence"), dict):
            raise ValueError("expected a verification with an evidence object")
        vid = require_text(row.get("id"), "verification id")
        if vid in ids:
            raise ValueError(f"duplicate verification {vid!r}")
        ids.add(vid)
        verifier = require_text(row.get("verifier"), "verifier")
        groups["verifier", verifier].append(vid)
        evidence = row["evidence"]
        cited = False
        for key in ("log_sha256", "ci_run"):
            if key not in evidence:
                continue
            value = require_text(evidence[key], key)
            if key == "log_sha256" and not re.fullmatch("[0-9a-f]{64}", value):
                raise ValueError(f"invalid log digest in {vid!r}")
            groups[key, value].append(vid)
            cited = True
        if not cited:
            uncited.append(vid)

    # Do not merge groups transitively. Sharing a reviewer with B and a
    # log with C does not establish a shared log between B and C.
    return {
        "result_id": result_id,
        "records_scanned": len(ids),
        "reported_gap_count": len(gaps),
        "without_log_or_run": sorted(uncited),
        "repeated_references": [
            {"field": key, "records": sorted(members)}
            for (key, _), members in sorted(groups.items()) if len(members) > 1
        ],
        "limit": "Exact references only. Independence remains unverified.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", help="JSON evidence trail (default stdin)")
    args = parser.parse_args()
    try:
        raw = args.file.read_bytes() if args.file else sys.stdin.buffer.read()
        trail = json.loads(raw, object_pairs_hook=unique_keys)
        print(json.dumps(compare(trail), indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
