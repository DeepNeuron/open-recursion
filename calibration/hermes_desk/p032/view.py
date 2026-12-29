"""Build a self-contained replay from the sealed calls and synthetic panel."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from . import battery, benchmark as b, lab, panel, protocol as p


def build():
    r = b.score()
    data = dict(seats=p.SEATS, traces=panel.TRACES, options=p.OPTIONS, rigs={},
                stats={a: r["stats"][a] for a in b.PRIMARY})
    for k in panel.HELD:
        industry = panel.layouts.prior.RIGS[k][0]
        stages = {a: r["rules"][industry][a] for a in b.PRIMARY}
        programs = sorted({rule for row in stages.values() for rule in row.values()} |
                          {"EQIG", "FQIG", "EBIG", "EQTG", "EPIG", "EQLG", "EQVG"})
        profiles = {}
        for v in panel.TRACES:
            profiles[v] = dict(steps=[asdict(s) for s in panel.traces(k)[v]],
                               verdicts={rule: battery.grade(k, v, rule) for rule in programs},
                               records={rule: [asdict(x) for x in lab.run(k, v, rule)]
                                        for rule in programs})
        data["rigs"][k] = dict(industry=industry, roster=panel.roster(k),
                               rules=stages, profiles=profiles)
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
