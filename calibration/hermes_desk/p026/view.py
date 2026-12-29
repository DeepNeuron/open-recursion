"""Generate the standalone experiment desk from the frozen log."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, lab, protocol as p


def build():
    report = b.score()
    for name, data in report["cases"].items():
        data["menu"] = lab.TASKS[name]
        data["pairs"] = [pair for pair, _ in lab.candidates(name.split("_")[0])]
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(report, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
