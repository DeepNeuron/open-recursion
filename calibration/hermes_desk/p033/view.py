"""Offline counterfactual audit explorer. Rebuild all paths from the frozen menu."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from . import benchmark as b, lab, panel, protocol as p


def build():
    report = b.score()
    data = dict(report, roles=p.SEATS, domains=panel.DOMAINS, cases=list(panel.CASES))
    for m, c in zip(panel.PANEL, data["controls"], strict=True):
        c["policies"] = {}
        for code in panel.PLANS:
            r = lab.evaluate(m, code)
            c["policies"][code] = dict(r, paths=[asdict(x) for x in r["paths"]])
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
