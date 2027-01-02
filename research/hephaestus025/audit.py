"""Audit a matched action record or bound the count from anonymous summaries."""
from argparse import ArgumentParser
import json
from pathlib import Path

from .reader import bounds, inspect


def audit(record):
    if not isinstance(record, dict):
        raise ValueError("need an object")
    if "triples" in record:
        if not set(record) <= {"triples", "odd", "error"}:
            raise ValueError("unexpected field in aggregate record")
        return bounds(**record)
    arms = ("quiet", "cue", "probe", "both")
    if set(record) != {"reference", "reported", *arms}:
        raise ValueError("need a reference, all four action traces and reported")
    return inspect(record["reference"], [record[a] for a in arms], record["reported"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    inp = parser.parse_args()
    try:
        print(json.dumps(audit(json.loads(inp.record.read_text())), indent=2))
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))
