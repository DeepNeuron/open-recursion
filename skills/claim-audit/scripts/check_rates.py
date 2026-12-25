"""Bound exact changes in binary success rates using only declared counts."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate field {key!r}")
        obj[key] = value
    return obj


def bounds(group):
    if not isinstance(group, dict) or group.keys() != {"successes", "trials", "unknown"}:
        raise ValueError("each group needs successes, trials and unknown")
    if any(type(x) is not int or x < 0 for x in group.values()):
        raise ValueError("counts must be nonnegative integers")
    wins, total, missing = group["successes"], group["trials"], group["unknown"]
    if not total or wins + missing > total:
        raise ValueError("invalid trial counts")
    return Fraction(wins, total), Fraction(wins + missing, total)


def check(row):
    fields = {"id", "claim", "source", "baseline", "candidate", "unit", "change"}
    if not isinstance(row, dict) or row.keys() != fields:
        raise ValueError(f"expected fields {sorted(fields)}")
    for key in ("id", "claim", "source"):
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError(f"missing or blank {key}")
    if type(row["change"]) is not int:
        raise ValueError("change must be an exact integer")
    low_b, high_b = bounds(row["baseline"])
    low_c, high_c = bounds(row["candidate"])
    result = {"id": row["id"], "unit": row["unit"], "claimed": row["change"]}
    if row["unit"] == "percentage_points":
        low, high = 100 * (low_c - high_b), 100 * (high_c - low_b)
    elif row["unit"] == "relative_percent":
        if not low_b:
            return dict(result, arithmetic="unresolved", reason="baseline can be zero")
        low, high = 100 * (low_c / high_b - 1), 100 * (high_c / low_b - 1)
    else:
        raise ValueError("unit must be percentage_points or relative_percent")

    # A possible completion of the missing outcomes is not an observation.
    if not low <= row["change"] <= high:
        verdict = "mismatch"
    elif low == high:
        verdict = "match"
    else:
        verdict = "unresolved"
        if low_b == high_b:
            change = Fraction(row["change"], 100)
            target_rate = (low_b + change if row["unit"] == "percentage_points"
                           else low_b * (1 + change))
            candidate = row["candidate"]
            target = target_rate * candidate["trials"]
            # The bounds check above guarantees the target is in range.
            if target.denominator != 1:
                verdict = "mismatch"
                result["reason"] = "exact change requires a fractional success count"
            else:
                result["required_candidate_successes"] = target.numerator
                result["required_unknown_successes"] = target.numerator - candidate["successes"]
    return dict(result, arithmetic=verdict, bounds=[str(low), str(high)])


def audit(raw):
    rows = json.loads(raw, object_pairs_hook=unique_keys)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty JSON array")
    results = [check(row) for row in rows]
    if len({item["id"] for item in results}) != len(results):
        raise ValueError("duplicate record ID")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", help="JSON array (default stdin)")
    args = parser.parse_args()
    try:
        raw = args.file.read_bytes() if args.file else sys.stdin.buffer.read()
        print(json.dumps(audit(raw), indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
