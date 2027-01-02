"""Decode protected port orders, optionally comparing two snapshots."""
from argparse import ArgumentParser
from pathlib import Path
import json

from .replay import decode, magnitude, patterns


def snapshot(order):
    rows = json.loads(Path(__file__).with_name("plans.json").read_text())["protected"]["rows"]
    ports = set(range(len(rows)))
    if (len(order) not in (7, 8) or len(set(order)) != len(order)
            or any(type(i) is not int or i not in ports for i in order)):
        raise ValueError("supply seven or eight distinct port indices from 0 through 7")
    worlds = patterns()
    levels = [[magnitude(row, w) for row in rows] for w in worlds]
    ids = decode(order, levels, 1)
    if len(ids) != 1:
        raise ValueError("order inconsistent with the protected instrument model")
    return worlds[ids[0]]


def changes(before, after):
    x, y = snapshot(before), snapshot(after)
    return [beam for beam, a, b in zip("BCD", x[1:], y[1:]) if a != b]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("order", nargs="+", type=int, help="dim to bright")
    parser.add_argument("--after", nargs="+", type=int)
    args = parser.parse_args()
    try:
        if args.after is None:
            print("Effective signs ABCD", "".join("+" if x == 1 else "-"
                                               for x in snapshot(args.order)))
        else:
            print("Changed relative to A under stable wiring",
                  ", ".join(changes(args.order, args.after)) or "none")
    except ValueError as exc:
        parser.error(str(exc))
