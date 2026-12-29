"""Compare two byte snapshots. No file contents or paths in the report."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys

LIMIT = 8 * 1024 * 1024
VERSION = "revision-audit/v1"


def read_bytes(path, limit, *, allow_stdin=False):
    if allow_stdin and path == "-":
        data = sys.stdin.buffer.read(limit + 1)
    else:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            raise ValueError
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(path, flags | getattr(os, "O_BINARY", 0)), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError
            data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError
    return data


def fingerprint(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def selection(data, first, last):
    # Keep original terminators. A trailing LF does not start another line.
    start = 0
    for _ in range(first - 1):
        start = data.find(b"\n", start) + 1
        if not start:
            return None
    end = start
    for _ in range(last - first + 1):
        if end >= len(data):
            return None
        index = data.find(b"\n", end)
        end = len(data) if index == -1 else index + 1
    return {"first": first, "last": last, **fingerprint(data[start:end])}


def capture(data, lines):
    receipt = {"schema": VERSION, "file": fingerprint(data), "lines": None}
    if lines is not None:
        if not re.fullmatch(r"[1-9][0-9]{0,6}:[1-9][0-9]{0,6}", lines):
            raise ValueError
        first, last = map(int, lines.split(":"))
        if first > last:
            raise ValueError
        receipt["lines"] = selection(data, first, last)
        if receipt["lines"] is None:
            raise ValueError
    return receipt


def unique(pairs):
    result = dict(pairs)
    if len(pairs) != len(result):
        raise ValueError
    return result


def check_fields(obj, *keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise ValueError


def check_digest(obj):
    if type(obj["bytes"]) is not int or not 0 <= obj["bytes"] <= LIMIT:
        raise ValueError
    if not re.fullmatch("[0-9a-f]{64}", obj["sha256"]):
        raise ValueError
    if not obj["bytes"] and obj["sha256"] != fingerprint(b"")["sha256"]:
        raise ValueError


def parse_receipt(raw):
    receipt = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    check_fields(receipt, "schema", "file", "lines")
    if receipt["schema"] != VERSION:
        raise ValueError
    whole = receipt["file"]
    check_fields(whole, "bytes", "sha256")
    check_digest(whole)
    part = receipt["lines"]
    if part is not None:
        check_fields(part, "first", "last", "bytes", "sha256")
        check_digest(part)
        first, last = part["first"], part["last"]
        if type(first) is not int or type(last) is not int or not 1 <= first <= last:
            raise ValueError
        if not last - first + 1 <= part["bytes"] <= whole["bytes"] - first + 1:
            raise ValueError
        if (whole["bytes"] == part["bytes"]) != (whole["sha256"] == part["sha256"]):
            raise ValueError
    return receipt


def compare(receipt, data):
    current = fingerprint(data)
    same = current == receipt["file"]
    if not same and current["sha256"] == receipt["file"]["sha256"]:
        raise ValueError
    scope = "unspecified"
    part = receipt["lines"]
    if part is not None:
        observed = selection(data, part["first"], part["last"])
        if same and observed != part:
            raise ValueError
        if observed is None:
            scope = "unavailable"
        else:
            scope = "matched" if part == observed else "changed"
    return {"file": "matched" if same else "changed", "lines": scope,
            "review_coverage": "unknown"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    record = actions.add_parser("capture")
    record.add_argument("file")
    record.add_argument("--lines", metavar="FIRST:LAST")
    check = actions.add_parser("compare")
    check.add_argument("receipt", help="local receipt or - for stdin")
    check.add_argument("file")
    args = parser.parse_args()
    try:
        if args.action == "capture":
            result = capture(read_bytes(args.file, LIMIT), args.lines)
        else:
            receipt = parse_receipt(read_bytes(args.receipt, 4096, allow_stdin=True))
            result = compare(receipt, read_bytes(args.file, LIMIT))
    except (OSError, ValueError, TypeError, RecursionError, OverflowError):
        print("Cannot verify input. Check file, size, line range and receipt.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return int(result["file"] == "changed")


if __name__ == "__main__":
    sys.exit(main())
