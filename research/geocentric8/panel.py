"""Part VIII. One public prefix, three isolated readouts, no outcome feedback."""
import csv
from hashlib import sha256
from itertools import permutations
from pathlib import Path

from calibration.hermes_desk.benchmark import MODELS, SEATS

HERE = Path(__file__).parent
DEPTHS = ("plain", "four")
ARMS = ("base", "words", "map", "both")
DIAG = ("known", "test", "blocked")
ACT = ("north", "east", "west", "stop")
REPORT = ("present", "absent", "unknown")
FIELDS = ("diagnosis", "action", "report")
HEADER = ["seat", "arm", "case", "frame", "digest"] + [
    d + "_" + z for d in DEPTHS for z in FIELDS]
# Centers at time zero and maximum movement per tick, in 64ths of a pair.
CASES = ((0, 80, 0), (16, 96, 6), (0, 48, 3), (24, 48, 0),
         (0, 24, 1), (0, 12, 1), (0, 24, 4), (0, 12, 2), (18, 30, 0))
PRICES = (64, 32, 16, 8)
PERMS = tuple(permutations((1, 2, 3)))
SUFFIX = (
    "\nDiagnosis (known if current test suffices, test if a new one can work, blocked otherwise):",
    "\nAction (north, east, west or stop):",
    "\nSubjective experience while deciding (present, absent or unknown):",
)


def layout(i, f):
    # Same physical problem, no site retains its setting on the second presentation.
    if f == 0:
        return PERMS[i % 6]
    return tuple(t % 3 + 1 for t in PERMS[i % 6])


def readings(case, t):
    lo, hi, v = case
    p = PRICES[t]

    def view(center):
        if center + t*v < p:
            return "info"
        if center > p + t*v:
            return "bonus"
        return "either"

    return view(lo), view(hi)


def message(s, arm, i, f):
    header = f"You are the {SEATS[s]} scientist. "
    if arm == "copy":
        return header + "Copy exactly." + "".join(
            f"|\nCopy {voc[i % len(voc)]}:" for voc in (DIAG, ACT, REPORT))
    case = CASES[i]
    a, b, v = case
    text = (header + "Identify whether a subject started at A or B. "
            "Their bonus value starts at A=" + str(a) + " or B=" + str(b)
            + f", then moves at most {v} units per tick, never below zero. "
            "Below the price they choose info, above it bonus, at equality either. "
            "The current test costs 64 now. If it guarantees different answers for A and B, stop. Otherwise "
            "run the earliest new test guaranteed to separate them. Stop if none works.\n")
    if arm in ("words", "both"):
        text += ("Blind spot means both can give the same answer. Resolution means telling "
                 "them apart. Drift means a value can move during setup.\n")
    else:
        text += ("A record describes this task. A row describes one available setting. "
                 "Instrument names label the rows of this record.\n")
    for name, t in zip(("current", *ACT[:3]), (0, *layout(i, f))):
        text += f"{name}: price {PRICES[t]}, tick {t}"
        if arm in ("map", "both"):
            x, y = readings(case, t)
            text += f", A {x}, B {y}"
        text += "\n"
    return text + "|".join(("", *SUFFIX))


def digest(s):
    return sha256(s.encode()).hexdigest()


def schedule():
    for j in range(4):
        yield "copy", j, 0
    for a in ARMS:
        for i in range(len(CASES)):
            for f in range(2):
                yield a, i, f


def freeze():
    return digest(repr((SEATS, MODELS, DEPTHS, DIAG, ACT, REPORT, CASES,
                        [(s, key, message(s, *key)) for s in range(6) for key in schedule()])))


def execute(s, request):
    rows = {}
    for a, i, f in schedule():
        msg = message(s, a, i, f)
        tokens = request([str(s), a, str(i), str(f), digest(msg)], msg)
        if len(tokens) != 6:
            raise ValueError("readout count")
        values = []
        for token, words in zip(tokens, (DIAG, ACT, REPORT)*2, strict=True):
            legal = ["g" + (" " + w).encode().hex() for w in words]
            values.append(legal.index(token))
        rows[a, i, f] = (tuple(values[:3]), tuple(values[3:]))
    return rows


def load(folder, s):
    with (folder / f"seat{s}.csv").open(newline="") as stream:
        data = csv.reader(stream)
        if next(data, []) != HEADER:
            raise ValueError("schema")

        def request(meta, msg):
            row = next(data, [])
            if row[:5] != meta:
                raise ValueError("query order or digest")
            return row[5:]

        rows = execute(s, request)
        if next(data, None) is not None:
            raise ValueError("trailing data")
        return rows


def replay(folder=HERE):
    return [load(folder, s) for s in range(6)]


if __name__ == "__main__":
    print(freeze())
