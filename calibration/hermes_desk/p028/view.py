"""Build a portable, offline comparison of the same fault under two labelings."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, lab, protocol as p


def build():
    report = b.score()
    data = dict(rigs={k: lab.RIGS[k] for k in lab.HELD}, rules=report["rules"],
                teams=report["teams"], keys=lab.RULES, seats=p.SEATS, menus={})
    for name, case in report["cases"].items():
        m = lab.menu(case["rig"], case["condition"])
        data["menus"][name] = dict(checks=[row[:2] for row in m.values()],
                                   best=case["minimum"], first=case["root"],
                                   swaps={r: t["swap"] for r, t in case["trials"].items()})
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
