"""Build one offline strategy replay with all recorded rules and outcomes."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, lab, protocol as p


def build():
    data = b.score()
    for case in data["cases"].values():
        rig = case["rig"]
        stations = lab.RIGS[rig][1].split("|")
        case["stations"] = [stations[i] for i in lab.order(rig, "columns", case["view"], 5)]
    data["practice"] = {f: {r: sum(lab.feedback(f, r)) for r in lab.RULES}
                        for f in lab.INDUSTRIES}
    data["seats"] = p.SEATS
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
