"""Build a standalone inspection page from the recorded ballots and Python replay."""
import argparse
import json
from pathlib import Path

from .benchmark import CASES, HERE, replay


def build(path):
    summary = replay(path)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    for case, (_, venues, tape), row in zip(summary["cases"], CASES, rows, strict=True):
        case.update(venues=venues, tape=tape, agents=row["agents"])
    return (HERE / "viewer.html").read_text().replace(
        "/* STARS */", (HERE.parents[1] / "playground/parallax/stars.js").read_text()
    ).replace("/* DATA */null", json.dumps(summary).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--votes", type=Path, default=HERE / "votes.jsonl")
    args = parser.parse_args()
    page = build(args.votes)
    with args.output.open("x", encoding="utf-8") as dest:
        dest.write(page)
