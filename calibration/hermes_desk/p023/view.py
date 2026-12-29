"""Generate a self-contained experimental design lab from the verified responses."""
import argparse
import json
from pathlib import Path

from . import lab, protocol as p, benchmark as b


def payload(report):
    racks = {}
    for name, (rig, settings) in lab.RACKS.items():
        observed, predictions = lab.experiment(rig, settings)
        racks[name] = dict(rig=rig, observed=observed, predictions=predictions,
                           answer=lab.old.solutions(rig, "native")[0][4:],
                           settings=settings, order=lab.PERM[name])
    return dict(report=report, racks=racks, seats=p.SEATS)


def build(report):
    template = (p.HERE / "viewer.html").read_text()
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return template.replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload(report), separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build(b.score())
    with args.output.open("x", encoding="utf-8") as out:
        out.write(page)
