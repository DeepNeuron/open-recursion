"""Build an offline repair replay with a separate seven-pair certificate explorer."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, lab, protocol as p


def build():
    report = b.score()
    layouts = [dict(title=f"{m.domain} / {m.version}", links=m.links,
                    pairs=[lab.describe(i, j) for j in range(7)])
               for i, m in enumerate(lab.LAYOUTS)]
    lessons = []
    for bits in range(128):
        memory = tuple(i for i in range(7) if bits & (1 << i))
        lessons.append(lab.remaining(0, memory))
    data = dict(report, layouts=layouts, pairs=lab.PAIRS, roles=p.SEATS, lessons=lessons)
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
