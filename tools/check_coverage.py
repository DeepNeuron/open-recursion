"""Compare a committed roster of public slot IDs with an outcome ledger."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


STATUSES = ("reported", "failed", "unrun", "withheld")


def valid_id(value):
    return isinstance(value, str) and bool(value) and value == value.strip()


def coverage(roster, ledger):
    if not isinstance(roster, list) or not roster or not all(map(valid_id, roster)):
        raise ValueError("roster must be a nonempty JSON array of slot IDs")
    planned = set(roster)
    if len(planned) != len(roster):
        raise ValueError("a slot ID occurs more than once in the roster")
    if not isinstance(ledger, list):
        raise ValueError("ledger must be a JSON array of [slot ID, status] pairs")

    entries = defaultdict(list)
    for index, row in enumerate(ledger, start=1):
        if not isinstance(row, list) or len(row) != 2 or not valid_id(row[0]):
            raise ValueError(f"ledger row {index}: expected [slot ID, status]")
        slot, status = row
        if status not in STATUSES:
            raise ValueError(f"ledger row {index}: unknown status (expected {', '.join(STATUSES)})")
        entries[slot].append(status)

    statuses = Counter(dict.fromkeys(STATUSES, 0))
    for slot in planned.intersection(entries):
        if len(entries[slot]) == 1:
            statuses[entries[slot][0]] += 1

    return {
        "planned": len(planned),
        "accounted_once": sum(statuses.values()),
        "status_counts": statuses,
        "missing": sorted(planned.difference(entries)),
        "unexpected": sorted(entries.keys() - planned),
        "duplicates": {slot: len(rows) for slot, rows in sorted(entries.items()) if len(rows) > 1},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roster", type=Path)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--roster-sha256", required=True, action="append",
                        help="digest published before observation")
    args = parser.parse_args()
    if len(set(args.roster_sha256)) != 1:
        parser.error("conflicting --roster-sha256 commitments")
    try:
        raw = args.roster.read_bytes()
        if hashlib.sha256(raw).hexdigest() != args.roster_sha256[0]:
            raise ValueError("roster differs from the supplied SHA-256 commitment")
        report = coverage(json.loads(raw), json.loads(args.ledger.read_bytes()))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(bool(report["missing"] or report["unexpected"] or report["duplicates"]))


if __name__ == "__main__":
    raise SystemExit(main())
