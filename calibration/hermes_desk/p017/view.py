"""Create an offline requester and peer inspector from the bound response matrix."""
import argparse
import json
from pathlib import Path

from .benchmark import CASES, HERE, SEATS, domain_for, oriented, packet, replay


def build():
    data = replay()
    data["seats"] = SEATS
    for name in ("faults", "original"):
        for tape, case in zip(CASES, data[name]["cases"], strict=True):
            case["domain"] = domain_for(case["venue"]) if case["venue"] else None
            if case["venue"]:
                notes, key, gain, _ = packet(tape, case["venue"])
                case["layouts"] = [oriented(notes, key, i)[0] for i in range(2)]
                case["gain"] = gain
    stars = (HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (HERE / "viewer.html").read_text().replace(
        "/* STARS */", stars).replace("/* DATA */null", json.dumps(
            data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build()
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(page)
