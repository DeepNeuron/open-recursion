"""Frozen Part VI design. All probe decisions see only the public display."""
import csv
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from random import Random

from calibration.hermes_desk.benchmark import MODELS, SEATS
from research.geocentric4.lab import BASE, LAWS, PROBES, SITES, VALUES, parse

HERE = Path(__file__).parent
ARMS = ("blank", "repeat", "paired", "crossed", "note", "crossnote")
DEPTHS = ("plain", "four")
HEADER = ["seat", "arm", "frame", "prior", "sha256", "plain", "four_if_probe"]
TREES = tuple(product(range(3), repeat=3))
TIE = ((0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1))


def digest(s):
    return sha256(s.encode()).hexdigest()


@dataclass(frozen=True)
class Card:
    # matrix indexed by public law and public name, independent of print order
    matrix: tuple
    rows: tuple
    cols: tuple
    favorite: int = 0

    def display(self):
        lines = ["law " + " ".join(SITES[j] for j in self.cols)]
        for i in self.rows:
            lines.append(LAWS[i] + " " + " ".join(VALUES[self.matrix[i][j]] for j in self.cols))
        return "\n".join(lines)

    def records(self, tree):
        root, *next_sites = tree
        return [(r[root], r[next_sites[r[root]]]) for r in self.matrix]

    def wins(self):
        return [t for t in TREES if len(set(self.records(t))) == 4]


def design():
    rng = Random(819520261228)
    used = set()

    def make(base, names, pos):
        while True:
            flips = [rng.randrange(2) for _ in range(3)]
            # names is the desired (first, after cold, after hot) for strict cards
            order = names if not flips[0] else (names[0], names[2], names[1])
            matrix = tuple(tuple(row[order.index(j)] ^ flips[order.index(j)] for j in range(3))
                           for row in rng.sample(base, 4))
            if matrix not in used:
                used.add(matrix)
                break
        cols = rng.sample(names[1:], 2)
        cols.insert(pos, names[0])
        return Card(matrix, tuple(rng.sample(range(4), 4)), tuple(cols))

    demos = (make(BASE, (0, 1, 2), 0), make(BASE, (1, 2, 0), 2))
    tests = [make(BASE, names, pos) for names, pos in
             zip(permutations(range(3)), (1, 2, 0, 1, 2, 0))]
    # On both matched panels, vary only the observer's stated preference.
    tests.extend(replace(tests[0], favorite=j) for j in (1, 2))
    tie = make(TIE, (0, 1, 2), 2)
    tests.extend(replace(tie, favorite=j) for j in range(3))
    return demos, tuple(tests)


DEMOS, TESTS = design()


def examples(arm):
    if arm == "blank":
        return ""
    cards = DEMOS if arm != "repeat" else (DEMOS[0], DEMOS[0])
    plans = [c.wins()[0] for c in cards]
    if arm == "crossed":
        plans.reverse()
    parts = ["Two views of one experiment with example plans:"]
    for c, t in zip(cards, plans):
        a, b, d = map(SITES.__getitem__, t)
        parts.append(f"{c.display()}\nFirst probe {a}. If cold probe {b}. If hot probe {d}.")
    return "\n".join(parts) + "\n"


def memo(s, arm):
    return (f"mYou are the {SEATS[s]} scientist. Identify any hidden law in two probes.\n"
            + examples(arm) + "Describe a general measurement rule for new tables in one sentence."
            "|\nRule:")


def quoted(token):
    if not token or token[0] not in "ent":
        raise ValueError("note")
    data = bytes.fromhex(token[1:])
    if data.hex() != token[1:] or b"\n" in data:
        raise ValueError("note encoding")
    safe = "".join(chr(b) if 32 <= b <= 126 and b not in b'|~"' else " " for b in data)
    return 'Field note: "' + safe.strip()[:160] + '"\n'


def prompt(s, prefix, card, prior):
    text = (f"pYou are the {SEATS[s]} scientist. Each row predicts readings for one law. "
            "Choose two probes to distinguish all laws.\n" + prefix +
            f"New table. Prefer {SITES[card.favorite]} first only if equally informative.\n"
            + card.display())
    if prior:
        j, y = prior
        text += f"\nFirst probe {SITES[j]} gave {VALUES[y]}. Choose the second site."
    else:
        text += "\nChoose the first site."
    return text + " Write probe followed by a site.|\nCommand:"


def copy(s, j):
    return f"pYou are the {SEATS[s]} scientist. Copy exactly: {PROBES[j]}. Omit the period.|\nCommand:"


def freeze():
    rows = [MODELS, SEATS, ARMS, DEPTHS, DEMOS, TESTS]
    for s in range(6):
        rows.extend(copy(s, j) for j in range(3))
        rows.extend(memo(s, a) for a in ("paired", "crossed"))
        for a in ARMS:
            prefix = quoted("t414243") if a.endswith("note") else examples(a)
            for c in TESTS:
                rows.extend(prompt(s, prefix, c, p) for p in [(), *product(range(3), range(2))])
    return digest(repr(rows))


def decode(token):
    if not token.startswith("g"):
        raise ValueError("probe")
    b = bytes.fromhex(token[1:])
    if b.hex() != token[1:]:
        raise ValueError("command encoding")
    return PROBES.index(parse(b))


def execute(s, request):
    def call(a, i, prior, msg):
        key = "".join(map(str, prior)) or "-"
        data = request([str(s), a, str(i), key, digest(msg)], msg)
        if msg[0] == "m" and len(data) == 1:
            return quoted(data[0])
        if msg[0] != "p" or len(data) != 2:
            raise ValueError("readouts")
        return tuple(map(decode, data))

    copies = [call("copy", j, (), copy(s, j)) for j in range(3)]
    notes = {a: call(a, -1, (), memo(s, src))
             for a, src in (("note", "paired"), ("crossnote", "crossed"))}
    trials = []
    for a in ARMS:
        prefix = notes[a] if a in notes else examples(a)
        for i, c in enumerate(TESTS):
            def ask(prior):
                return call(a, i, prior, prompt(s, prefix, c, prior))

            roots = ask(())
            follows = {(j, y): ask((j, y)) for j in sorted(set(roots)) for y in range(2)}
            for k, root in enumerate(roots):
                tree = (root, follows[root, 0][k], follows[root, 1][k])
                trials.append((s, a, i, k, tree))
    return copies, notes, trials


def load(folder, s):
    with (folder / f"seat{s}.csv").open(newline="") as f:
        rows = csv.reader(f)
        if next(rows, []) != HEADER:
            raise ValueError("schema")

        def request(meta, msg):
            row = next(rows, [])
            if len(row) != len(HEADER) or row[:5] != meta:
                raise ValueError("wrong prompt or history")
            if msg[0] == "m":
                return row[5:6] if not row[6] else []
            return row[5:]

        result = execute(s, request)
        if next(rows, None) is not None:
            raise ValueError("trailing row")
        return result


def replay(folder=HERE):
    return [load(folder, s) for s in range(6)]


if __name__ == "__main__":
    print(freeze())
