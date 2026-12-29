"""One supervised run. Three fixed stages, only the plain plan index flows forward."""
import csv
from hashlib import file_digest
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
    choices = {}
    with dest.open("x", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(p.HEADER)
        for stage in (p.initial, p.audit, p.construct):
            for s, model in enumerate(p.MODELS):
                tasks = list(p.initial(s) if stage is p.initial else p.follow(stage, s, choices))
                payload = "".join(msg + "\n" for _, _, _, msg in tasks)
                result = subprocess.run([binary.resolve(), weights / f"{model}.gguf"],
                                        input=payload, text=True, check=True,
                                        stdout=subprocess.PIPE, timeout=600)
                for row, line in zip(tasks, result.stdout.splitlines(), strict=True):
                    seat, key, width, msg = row
                    scores = list(map(int, line.split()))
                    if len(scores) != 3 * len(p.ARMS):
                        raise ValueError("incomplete scores")
                    out.writerow([seat, key, width, p.digest(msg), *scores])
                    if key.startswith("plan"):
                        choices[seat, int(key[-1])] = p.digit(scores[:3], width)
                f.flush()


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
