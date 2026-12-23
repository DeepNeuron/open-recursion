"""Compare a committed roster of public slot IDs with one or two outcome ledgers."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import re
from stat import S_ISREG


STATUSES = ("reported", "failed", "unrun", "withheld")


def valid_id(value):
    # json.loads(bytes) can preserve surrogate code units. They can be
    # distinct in a set yet serialize to the same JSON key as a real character.
    return (isinstance(value, str) and bool(value) and value == value.strip()
            and not re.search(r"[\ud800-\udfff]", value))


def _require_id(value, where):
    if not valid_id(value):
        raise ValueError(f"{where}: expected a nonempty Unicode slot ID "
                         "without leading or trailing whitespace")


def _planned_ids(roster):
    if not isinstance(roster, list) or not roster:
        raise ValueError("roster must be a nonempty JSON array of slot IDs")
    for index, slot in enumerate(roster, start=1):
        _require_id(slot, f"roster entry {index}")
    planned = set(roster)
    if len(planned) != len(roster):
        raise ValueError("a slot ID occurs more than once in the roster")
    return planned


def coverage(roster, ledger):
    return _audit(_planned_ids(roster), ledger)


def _audit(planned, ledger):
    if not isinstance(ledger, list):
        raise ValueError("ledger must be a JSON array of [slot ID, status] pairs")

    entries = defaultdict(list)
    for index, row in enumerate(ledger, start=1):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"ledger row {index}: expected [slot ID, status]")
        slot, status = row
        _require_id(slot, f"ledger row {index}")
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


def paired_coverage(roster, first, second):
    """Count each planned ID once, including gaps on either or both sides."""
    planned = _planned_ids(roster)

    def index(ledger, label):
        try:
            audit = _audit(planned, ledger)
        except ValueError as exc:
            raise ValueError(f"{label} ledger: {exc}") from exc
        # Never choose an attempt, even if repeated rows agree.
        by_id = {slot: "duplicate" if slot in audit["duplicates"] else status
                 for slot, status in ledger}
        return audit, by_id

    left, rows = index(first, "first")
    right, columns = index(second, "second")
    labels = (*STATUSES, "missing", "duplicate")
    pairs = {label: dict.fromkeys(labels, 0) for label in labels}
    for slot in roster:
        pairs[rows.get(slot, "missing")][columns.get(slot, "missing")] += 1
    return {"first": left, "second": right, "status_pairs": pairs}


def _decode_json(raw, label):
    try:
        return json.loads(raw)
    except RecursionError as exc:
        raise ValueError(f"{label}: JSON nesting exceeds the decoder limit") from exc
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from exc


def _read_file(path, label):
    try:
        # Opening a named pipe can wait indefinitely for a writer.
        if not S_ISREG(os.stat(path).st_mode):
            raise ValueError(f"{label}: expected a regular file at {str(path)!r}")
        with open(path, "rb") as stream:
            return stream.read()
    except OSError as exc:
        raise ValueError(f"{label}: {exc}") from exc


def _read_ledger(path, expected, side):
    raw = _read_file(path, f"{side} ledger")
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{side} ledger differs from the supplied SHA-256")
    return _decode_json(raw, f"{side} ledger")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    # Keep the supplied spelling through argument comparison, stat and open.
    # Path("ledger/") would silently select the regular file "ledger".
    parser.add_argument("roster")
    parser.add_argument("ledger")
    parser.add_argument("--compare-with", action="append", metavar="LEDGER",
                        help="count status pairs by planned ID against a second ledger "
                             "(repeat only with the same spelling)")
    parser.add_argument("--roster-sha256", required=True, action="append",
                        help="digest published before observation")
    parser.add_argument("--include-roster-sha256", action="store_true",
                        help="include the verified roster digest once in the report")
    parser.add_argument("--ledger-sha256", action="append", metavar="SHA256",
                        help="verify the exact bytes of the positional ledger")
    parser.add_argument("--second-ledger-sha256", action="append", metavar="SHA256",
                        help="verify the exact bytes of the --compare-with ledger")
    args = parser.parse_args()

    def single(values, label):
        if not values:
            return None
        if len(set(values)) != 1:
            parser.error(f"conflicting {label}")
        return values[0]

    roster_sha = single(args.roster_sha256, "--roster-sha256 commitments")
    second_path = single(args.compare_with, "--compare-with paths")
    first_sha = single(args.ledger_sha256, "--ledger-sha256 values")
    second_sha = single(args.second_ledger_sha256, "--second-ledger-sha256 values")
    if second_sha is not None and second_path is None:
        parser.error("--second-ledger-sha256 requires --compare-with")
    try:
        raw = _read_file(args.roster, "roster")
        if hashlib.sha256(raw).hexdigest() != roster_sha:
            raise ValueError("roster differs from the supplied SHA-256 commitment")
        roster = _decode_json(raw, "roster")
        ledger = _read_ledger(args.ledger, first_sha, "first")
        if second_path is not None:
            other = _read_ledger(second_path, second_sha, "second")
            report = paired_coverage(roster, ledger, other)
            audits = (report["first"], report["second"])
        else:
            report = coverage(roster, ledger)
            audits = (report,)
    except ValueError as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    if args.include_roster_sha256:
        report["roster_sha256"] = roster_sha
    for audit, digest in zip(audits, (first_sha, second_sha)):
        if digest is not None:
            audit["ledger_sha256"] = digest
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(any(a["missing"] or a["unexpected"] or a["duplicates"] for a in audits))


if __name__ == "__main__":
    raise SystemExit(main())
