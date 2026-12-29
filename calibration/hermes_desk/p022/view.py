"""Offline structure lab. Look up every bit edit in the same finite checker as replay."""
import argparse
import json
from itertools import product
from pathlib import Path

from . import benchmark as b
from . import protocol as p
from . import structures as lab


def payload(report):
    panels = {}
    for c, o in product(lab.CASES, lab.ORDERS):
        spec = lab.instrument(c, o)
        size = 4 if c in lab.MONOIDS else 8
        lookup = {}
        for i in range(2**size):
            word = f"{i:0{size}b}"
            predicted = b.trial(c, o, word).get("prediction", ())
            lookup[word] = [lab.witness(spec, word), "".join(map(str, predicted))]
        panels[c, o] = dict(spec=spec, lookup=lookup, solutions=lab.solutions(c, o),
                            clean=lab.measurements(c) if c in lab.UNIQUE else (),
                            fault=lab.fault(c) if c in lab.UNIQUE else ())
    return dict(cases={c: {o: panels[c, o] for o in lab.ORDERS} for c in lab.CASES},
                agents=p.SEATS, report=report)


def build(report):
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    source = (p.HERE / "viewer.html").read_text()
    return source.replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload(report), separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build(b.score())
    with args.output.open("x", encoding="utf-8") as out:
        out.write(page)
