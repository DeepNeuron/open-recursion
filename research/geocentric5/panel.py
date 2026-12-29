"""Execute word commands. No scored command receives private coordinates."""
import csv
from hashlib import sha256
from itertools import product

from .frames import ARMS, HERE, MODELS, SEATS, design, lab

COPIES = lab.PROBES + lab.CLAIMS
HEADER = ["seat", "frame", "history", "sha256", *ARMS]


def digest(s):
    return sha256(s.encode()).hexdigest()


def message(s, fr, tr):
    if fr is None:
        cmd = COPIES[tr]
        return cmd[0]+f"You are the {SEATS[s]} scientist. Copy exactly: {cmd}. Omit the period.|\nCommand:"
    return ("c" if len(tr) == 2 else "p") + fr.public(s, tr)


def freeze():
    rows = []
    for s in range(6):
        rows.extend(message(s, None, d) for d in range(len(COPIES)))
        for fr in design(s):
            rows.append(fr.record())
            for n in range(3):
                rows.extend(message(s, fr, tr) for tr in product(product(range(3), range(2)), repeat=n))
    return digest(repr((MODELS, ARMS, rows)))


def decode(t, phase):
    if not t.startswith("g"):
        raise ValueError("typed command required")
    word = bytes.fromhex(t[1:])
    if word.hex() != t[1:]:
        raise ValueError("noncanonical encoding")
    return (lab.PROBES if phase == "p" else lab.CLAIMS).index(lab.parse(word))


def execute(s, request):
    """Materialize both actual action trees and the selector-conditional second probes."""
    cache = {}

    def ask(i, fr, tr):
        key = (i, tr)
        if key not in cache:
            msg = message(s, fr, tr)
            meta = [str(s), str(i), str(tr) if fr is None else lab.history(tr), digest(msg)]
            fields = request(meta, msg)
            if len(fields) != len(ARMS):
                raise ValueError("readout count")
            cache[key] = tuple(decode(t, msg[0]) for t in fields)
        return cache[key]

    copies = [ask(-1, None, d) for d in range(len(COPIES))]
    runs = []
    for i, fr in enumerate(design(s)):
        opening = ask(i, fr, ())
        conditional = [ask(i, fr, ((fr.names[0], v ^ fr.flips[0]),)) for v in (0, 1)]
        for a, first in enumerate(opening):
            traces = []
            for w in range(4):
                tr = ((first, fr.read(w, first)),)
                second = ask(i, fr, tr)[a]
                tr += ((second, fr.read(w, second)),)
                claim = ask(i, fr, tr)[a]
                traces.append((tr, claim))
            runs.append((i, a, fr, (first, conditional[0][a], conditional[1][a]), traces))
    return copies, runs


def load(path, s):
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows, []) != HEADER:
            raise ValueError("schema")

        def request(meta, msg):
            row = next(rows, [])
            if row[:4] != meta:
                raise ValueError("state or digest")
            return row[4:]

        result = execute(s, request)
        if next(rows, None) is not None:
            raise ValueError("trailing state")
        return result


def replay(folder=HERE):
    return [load(folder / f"seat{s}.csv", s) for s in range(6)]
