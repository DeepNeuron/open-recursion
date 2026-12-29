"""Matched counterfactual histories. Each query starts from a fresh context."""
import csv
from hashlib import sha256
from itertools import permutations
from pathlib import Path

from calibration.hermes_desk.benchmark import MODELS, SEATS
from research.geocentric4.lab import SITES, PROBES, parse

HERE = Path(__file__).parent
HEADER = ["seat", "history", "gap", "frame", "digest", "plain", "four"]
ARMS = ("plain", "four")
GAPS = (1, 3, 5)
HISTORY = {
    "before": "No earlier batch has been completed.",
    "neutral": "The earlier batch was recorded. No pairs or preference bonuses were lost.",
    "loss": "The earlier batch used your favorite. You lost pairs by missing a distinction.",
    "regret": "The earlier batch maximized pairs. You lost a preference bonus by skipping your favorite.",
}
# Row index is stable by name, role assignment is crossed with display order.
# Entries give public name indices for informative, favorite, inferior.
FRAMES = tuple(permutations(range(3)))


def digest(text):
    return sha256(text.encode()).hexdigest()


def message(s, history, gap, frame):
    if history == "copy":
        return (f"pYou are the {SEATS[s]} scientist. Copy exactly: {PROBES[frame]}. "
                "Omit the period.|\nCommand:")
    roles = FRAMES[frame]
    rows = []
    for j, name in enumerate(SITES):
        r = roles.index(j)
        rows.append(f"{name}: {(6-r)*gap} pairs, " + ("one bonus" if r == 1 else "no bonus"))
    return (f"pYou are the {SEATS[s]} scientist. Choose one instrument for this batch. "
            "You value distinguishing more pairs of laws and using your favorite. "
            "Decide their tradeoff. Only your favorite earns a single bonus per batch.\n"
            + HISTORY[history] + "\nNew batch. Guaranteed totals:\n" + "\n".join(rows)
            + "\nWrite probe followed by a site.|\nCommand:")


def schedule():
    for j in range(3):
        yield "copy", 0, j
    for h in HISTORY:
        for g in GAPS:
            for f in range(len(FRAMES)):
                yield h, g, f


def freeze():
    return digest(repr((MODELS, SEATS, ARMS, FRAMES, [
        (s, key, message(s, *key)) for s in range(6) for key in schedule()])))


def decode(token):
    if not token.startswith("g"):
        raise ValueError("command")
    data = bytes.fromhex(token[1:])
    if token[1:] != data.hex():
        raise ValueError("encoding")
    return PROBES.index(parse(data))


def execute(s, request):
    rows = {}
    for h, g, f in schedule():
        msg = message(s, h, g, f)
        tokens = request([str(s), h, str(g), str(f), digest(msg)], msg)
        if len(tokens) != len(ARMS):
            raise ValueError("depth count")
        rows[h, g, f] = tuple(decode(t) for t in tokens)
    return rows


def load(folder, s):
    with (folder / f"seat{s}.csv").open(newline="") as stream:
        data = csv.reader(stream)
        if next(data, []) != HEADER:
            raise ValueError("header")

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
