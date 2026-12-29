"""Build a standalone instrument bench from replayed decisions."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, protocol as p


def build():
    result = b.score()
    devices = []
    for i, bank in enumerate(p.BANKS):
        menu = []
        for d in p.DIGITS:
            v, j = p.experiment(i, d)
            menu.append([p.reference(i, 0, v), p.NEW[j]])
        devices.append(dict(name=bank[0], menu=menu,
                            bits=[[p.read(i, k, d) for d in p.DIGITS] for k in p.KEYS]))
    data = dict(devices=devices, keys=p.KEYS, roles=p.SEATS,
                traces=result["traces"], stats=result["stats"], balanced=result["balanced"])
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())
