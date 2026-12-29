"""Build a self-contained charter explorer and a separate frozen model replay."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from . import benchmark as b, lab, panel, protocol as p


def build():
    r = b.score()
    data = dict(charters=panel.CHARTERS, seats=p.SEATS, holders=panel.HOLDERS,
                variants=panel.VARIANTS, rigs={}, stats={a: r["stats"][a] for a in b.PRIMARY})
    for k in panel.HELD:
        industry, labels, _ = panel.layouts.prior.RIGS[k]
        stages = {a: r["rules"][industry][a] for a in b.PRIMARY}
        programs = sorted({rule for row in stages.values() for rule in row.values()})
        profiles = {}
        for v in panel.VARIANTS:
            c = panel.case(k, v)
            profiles[v] = dict(profile=asdict(c), expected=b.record(lab.reference(c)),
                               verdicts={rule: lab.grade(k, v, rule) for rule in programs})
        data["rigs"][k] = dict(labels=labels.split("|"), endpoints=panel.endpoints(k),
                              rules=stages, profiles=profiles)
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
