"""A separate calibration experiment. No price questions or shared trials."""
import csv
from hashlib import file_digest
from pathlib import Path
import select
import subprocess
import sys

from calibration.hermes_desk.collect import WEIGHTS
from . import panel as p

ARMS = ("pairs", "relation")
ROOT = p.HERE / "convention"
VOCAB = (p.DIAG, p.ACT, p.REPORT)
LEFT_RIGHT = ("left", "right")


def schedule():
    for i in range(4):
        yield "copy", i, 0
    for arm in ARMS:
        for i in range(4):
            for f in range(3):  # two possible calibrations and one missing calibration
                yield arm, i, f


def prompt(s, arm, i, f):
    header = f"You are the {p.SEATS[s]} scientist. Signal lab. "
    if arm == "copy":
        return header + "Repeat literally." + "".join(
            f"|\nCopy {v[i % len(v)]}:" for v in VOCAB)
    x, y = LEFT_RIGHT[i//2], LEFT_RIGHT[i%2]
    text = (header + "An action and a word encode a mode. "
            "Left-left and right-right encode one mode. Left-right and right-left encode the other. "
            "The code is fixed within this task. Modes are known and test. "
            "If known choose north. If test choose west. If uncertain answer blocked and stop.\n")
    if arm == "relation":
        text += "Agreement means same sides. Conflict means opposite sides. Compare the relations.\n"
    else:
        text += "A record has two sides. The action comes first. The word comes second.\n"
    if f == 2:
        text += "No labeled example.\n"
    else:
        text += f"Labeled example: left-{LEFT_RIGHT[f]} means known.\n"
    return (text + f"Now: {x}-{y}.|\nMode (known, test, blocked):"
            "|\nAction (north, east, west, stop):|" + p.SUFFIX[2])


def freeze():
    return p.digest(repr((p.SEATS, p.MODELS, p.DEPTHS, VOCAB,
                          [(s, k, prompt(s, *k)) for s in range(6) for k in schedule()])))


def execute(s, request):
    rows = {}
    for arm, i, f in schedule():
        text = prompt(s, arm, i, f)
        data = request([str(s), arm, str(i), str(f), p.digest(text)], text)
        values = [["g" + (" "+w).encode().hex() for w in words].index(token)
                  for token, words in zip(data, VOCAB*2, strict=True)]
        rows[arm, i, f] = (tuple(values[:3]), tuple(values[3:]))
    return rows


def load(directory, s):
    with (directory / f"seat{s}.csv").open(newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != p.HEADER:
            raise ValueError("schema")

        def request(meta, text):
            row = next(reader, [])
            if row[:5] != meta:
                raise ValueError("order or digest")
            return row[5:]

        rows = execute(s, request)
        if next(reader, None) is not None:
            raise ValueError("trailing row")
        return rows


def collect(binary, weights, directory):
    directory.mkdir()
    for name, expected in WEIGHTS.items():
        with (weights / f"{name}.gguf").open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("weight mismatch")
    # Only one process at a time. A failed request prevents all later seats.
    for s in (0, 3, 2, 5, 1, 4):
        model = weights / f"{p.MODELS[s]}.gguf"
        with (directory / f"seat{s}.csv").open("x", newline="") as stream, subprocess.Popen(
                [binary.resolve(), model], text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(p.HEADER)

            def request(meta, text):
                proc.stdin.write(text.replace("\n", "~")+"\n")
                proc.stdin.flush()
                if not select.select([proc.stdout], [], [], 600)[0]:
                    raise TimeoutError("decoder")
                data = proc.stdout.readline().split()
                writer.writerow(meta + data)
                stream.flush()
                return data

            try:
                execute(s, request)
                proc.stdin.close()
                if proc.wait(timeout=60):
                    raise ValueError("model exit")
            finally:
                if proc.poll() is None:
                    proc.kill()


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(freeze())
    else:
        collect(*map(Path, sys.argv[1:]))
