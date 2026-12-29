"""Build a self-contained counterexample explorer and proposal replay."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from . import benchmark as b, lab, panel, protocol as p


def build():
    report = b.score()
    worlds = [dict(id=w, old=panel.legacy(w), label=panel.label(w), train=w in panel.PRACTICE,
                   blind=w in b.BLIND) for w in panel.WORLDS]
    layouts = [dict(asdict(x), signals=[panel.bits(w, x.links) for w in panel.WORLDS])
               for x in panel.LAYOUTS]
    data = dict(report, roles=p.SEATS, layouts=layouts, worlds=worlds,
                clauses=lab.CLAUSES, pairs=lab.conflicts(panel.WORLDS))
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
