"""One supervised frozen-weight collection into a new CSV."""
import csv
from hashlib import file_digest
from itertools import groupby
from pathlib import Path
import subprocess
import sys

from calibration.hermes_desk.collect import WEIGHTS
from . import panel as p


def collect(binary, weights, output):
    with output.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(p.HEADER)
        for model, group in groupby(p.schedule(), key=lambda k: p.MODELS[k[0]]):
            path = weights / (model + ".gguf")
            with path.open("rb") as w:
                if file_digest(w, "sha256").hexdigest() != WEIGHTS[model]:
                    raise ValueError("unexpected weights")
            tasks = list(group)
            payload = "".join(msg.replace("\n", "~") + "\n" for *_, msg in tasks)
            run = subprocess.run([binary.resolve(), path], input=payload, text=True,
                                 stdout=subprocess.PIPE, timeout=1200, check=True)
            for (seat, task, width, msg), line in zip(tasks, run.stdout.splitlines(), strict=True):
                scores = list(map(int, line.split()))
                if len(scores) != 10:
                    raise ValueError("incomplete digit scores")
                writer.writerow([seat, task, width, p.digest(msg), *scores])
            f.flush()


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
