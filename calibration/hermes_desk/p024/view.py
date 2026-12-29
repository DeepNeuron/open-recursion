"""Build a local instrument lab. The browser simulates gates from the pin readings."""
import argparse
import json
from pathlib import Path

from . import lab, protocol as p, benchmark as b


def payload(report):
    tasks = {}
    for case in lab.TRANSFER | lab.SEALED:
        tasks[case] = {}
        for order in lab.ORDERS:
            pairs, pins, rivals, measured = lab.simulator(case, order)
            tasks[case][order] = dict(
                pairs=pairs, pins=pins, rivals=rivals, measured=measured,
                allowed=lab.CASES[case][2], flips=lab.flips(case, order),
                wires=lab.wiring(case, order),
                reuse=[p.compile_rule(case, order, st["rules"]) for st in report["stages"]],
                live={s: [a["rows"][case][order][s]["expr"] for a in report["arms"].values()]
                      for s in p.SEATS})
    return dict(tasks=tasks, stages=report["stages"],
                paired=[a["total"]["paired"] for a in report["arms"].values()])


def build(report):
    source = (p.HERE / "viewer.html").read_text()
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return source.replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload(report), separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as out:
        out.write(build(b.score()))
