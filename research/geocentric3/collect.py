"""Supervised frozen panel. Evaluation never requires inference."""
import csv
from hashlib import file_digest
from itertools import groupby
from pathlib import Path
import subprocess
import sys

from calibration.hermes_desk.collect import WEIGHTS
from . import panel as p


def collect(binary, weights, dest):
    for name, expected in WEIGHTS.items():
        with (weights / f"{name}.gguf").open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("weight mismatch")
    with dest.open("x", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(p.HEADER)
        for s, group in groupby(p.schedule(), key=lambda row: row[0]):
            tasks = list(group)
            payload = "".join(row[-1] + "\n" for row in tasks)
            result = subprocess.run([binary.resolve(), weights / f"{p.MODELS[s]}.gguf"],
                                    input=payload, text=True, check=True,
                                    stdout=subprocess.PIPE, timeout=900)
            for row, line in zip(tasks, result.stdout.splitlines(), strict=True):
                scores = list(map(int, line.split()))
                if len(scores) != 3 * len(p.ARMS):
                    raise ValueError("incomplete scores")
                out.writerow([*row[:-1], p.digest(row[-1]), *scores])
            f.flush()


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
