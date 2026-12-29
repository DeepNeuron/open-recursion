"""Validate archived prefixes without assigning any partial scientific score."""
import csv
from pathlib import Path

from . import convention as c, panel as p


def audit():
    root = p.HERE / "failed"
    counts = []
    for s in range(6):
        path = root / f"seat{s}.csv"
        if not path.exists():
            counts.append(None)
            continue
        with path.open(newline="") as stream:
            header, *rows = csv.reader(stream)
        if header != p.HEADER or len(rows) > len(list(p.schedule())):
            raise ValueError("bad header or length")
        for row, key in zip(rows, p.schedule()):
            name, i, f = key
            if row[:5] != [str(s), name, str(i), str(f), p.digest(p.message(s, *key))]:
                raise ValueError("price prefix")
            for token, voc in zip(row[5:], c.VOCAB*2, strict=True):
                if token not in ["g" + (" "+w).encode().hex() for w in voc]:
                    raise ValueError("price grammar")
        counts.append(len(rows))
    with (root / "calibration" / "seat0.csv").open(newline="") as stream:
        failed = list(csv.reader(stream))
    if failed != [p.HEADER, ["0", "copy", "0", "0", p.digest(c.prompt(0, "copy", 0, 0))]]:
        raise ValueError("expected a first copy with no command bytes")
    for load in (lambda: p.replay(root), lambda: c.load(root / "calibration", 0)):
        try:
            load()
        except (ValueError, FileNotFoundError):
            continue
        raise ValueError("failed run accepted")
    return counts


if __name__ == "__main__":
    print("Price prefixes per role", audit(), "Calibration triples", 0)
