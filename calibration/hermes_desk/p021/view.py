"""Build a standalone, editable replay. All agent outputs are validated before embedding."""
import argparse
import json
from pathlib import Path

from . import protocol as p
from .benchmark import score


def build(report):
    cases = {}
    for name, (observed, readings, pool) in p.CASES.items():
        cases[name] = dict(initial=observed, gaps=readings, pool=pool, held=p.holdout(name),
                           vectors=p.candidates(name), formulas=[p.symbols()[v] for v in p.candidates(name)])
    payload = dict(cases=cases, grid=p.GRID, seats=p.SEATS, report=report)
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    page = (p.HERE / "viewer.html").read_text()
    return page.replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    html = build(score())
    with args.output.open("x", encoding="utf-8") as out:
        out.write(html)
