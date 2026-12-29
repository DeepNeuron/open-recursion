"""Build a portable, offline replay and editable coordinate lab."""
import argparse
from pathlib import Path
from fractions import Fraction
import json

from . import benchmark as b, lab, protocol as p


def payload(report):
    rows = {}
    for c in lab.FAMILIES:
        panels = [lab.panel(c, n) for n in lab.PHASES]
        oracle = []
        if c != lab.SEALED:
            for e in lab.BANKS[c][:2]:
                oracle.append(e if e[0] == "S" else e[0] + "".join(sorted(e[1:])))
        rows[c] = dict(panels=panels, oracle=oracle, history=report["proposals"][c])
    return dict(tasks=rows, forms=lab.FORMS, seats=p.SEATS, modes=lab.MODES,
                totals={k: v["total"] for k, v in report["stages"][-1].items()},
                random=round(float(Fraction(report["expected"])), 3))


def build(report):
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    source = (p.HERE / "viewer.html").read_text()
    return source.replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload(report), separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x", encoding="utf-8") as out:
        out.write(build(b.score()))
