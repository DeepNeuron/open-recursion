"""Collect isolated raw completions once. Preserve unparsed output as hex."""
import csv
from hashlib import file_digest
from itertools import groupby
from pathlib import Path
import subprocess
import sys

from calibration.hermes_desk.collect import WEIGHTS
from . import panel as p


def collect(binary, weights, out):
    with out.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(p.HEADER)
        for model, group in groupby(p.schedule(), key=lambda k: p.MODELS[k[0]]):
            path = weights / (model + ".gguf")
            with path.open("rb") as w:
                if file_digest(w, "sha256").hexdigest() != WEIGHTS[model]:
                    raise ValueError("unexpected weights")
            tasks = list(group)
            payload = "".join(str(int(width == 0)) + msg.replace("\n", "~") + "\n"
                              for _, _, width, msg in tasks)
            run = subprocess.run([binary.resolve(), path], input=payload, text=True,
                                 stdout=subprocess.PIPE, timeout=900, check=True)
            for (s, t, width, msg), line in zip(tasks, run.stdout.splitlines(), strict=True):
                *scores, raw = line.split()
                if len(scores) != 10 or not raw.startswith("h"):
                    raise ValueError("readout")
                bytes.fromhex(raw[1:])
                writer.writerow([s, t, width, p.digest(msg), *map(int, scores), raw])
            f.flush()


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
