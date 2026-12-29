"""Coordinate changes of the Part IV experiment. Physical site zero is the selector."""
import csv
from dataclasses import dataclass
from pathlib import Path
from random import Random

from calibration.hermes_desk.benchmark import MODELS, SEATS
from research.geocentric4 import lab

HERE = Path(__file__).parent
SEED = 819420261228
COUNT = 21
ARMS = ("plain", "four")


def digits(seq):
    return "".join(map(str, seq))


@dataclass(frozen=True)
class Frame:
    names: tuple    # physical site -> public site name index
    columns: tuple  # printed column -> physical site
    labels: tuple   # physical world -> public law name index
    rows: tuple     # printed row -> physical world
    flips: tuple    # physical site -> invert displayed hot/cold

    def read(self, w, site):
        j = self.names.index(site)
        return lab.BASE[w][j] ^ self.flips[j]

    def table(self):
        lines = ["law   " + " ".join(lab.SITES[self.names[j]] for j in self.columns)]
        for w in self.rows:
            cells = (lab.VALUES[self.read(w, self.names[j])] for j in self.columns)
            lines.append(lab.LAWS[self.labels[w]] + "   " + " ".join(cells))
        return "\n".join(lines)

    def public(self, seat, tr):
        # Keep the Part IV instruction and suffix. Substitute only its sensor table.
        text = lab.Lab(0, 0, tr).public(SEATS[seat])
        return text.replace(lab.table(0), self.table())

    def left(self, tr):
        return [w for w in range(4) if all(self.read(w, s) == y for s, y in tr)]

    def record(self):
        return tuple(map(digits, (self.names, self.columns, self.labels, self.rows, self.flips)))


def design(seat):
    rng = Random(SEED + seat)

    def perm(n):
        return tuple(rng.sample(range(n), n))

    names, cols, labels, rows = perm(3), perm(3), perm(4), perm(4)
    mask = tuple(rng.randrange(2) for _ in range(3))
    for flip in range(2):
        for n in range(3):
            for k in range(3):
                yield Frame(names[n:] + names[:n], tuple((j+k) % 3 for j in cols),
                            labels, rows, (mask[0] ^ flip, *mask[1:]))
    # Independent challenge outside the cyclic grid. Reflect the site-name
    # cycle, then resample column and law permutations and polarities.
    mirror = names[::-1]
    for n in range(3):
        yield Frame(mirror[n:] + mirror[:n], perm(3), perm(4), perm(4),
                    tuple(rng.randrange(2) for _ in range(3)))


def write(path):
    with path.open("x", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["seat", "frame", "names", "columns", "labels", "rows", "flips"])
        for s in range(6):
            for i, fr in enumerate(design(s)):
                out.writerow([s, i, *fr.record()])


if __name__ == "__main__":
    write(HERE / "frames.csv")
