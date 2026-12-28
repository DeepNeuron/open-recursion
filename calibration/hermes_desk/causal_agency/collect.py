"""One supervised collection. Writes a new file, never replaces a previous run."""
import csv
from hashlib import file_digest
from itertools import groupby
from pathlib import Path
import subprocess
import sys

from ..collect import WEIGHTS
from . import dispatch, protocol as p


def collect(binary, weights, checkout, path):
    bodies = dispatch.load(checkout)
    with path.open("x", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(p.HEADER)
        for model, block in groupby(p.schedule(), lambda key: p.MODELS[key[0]]):
            weight = weights / (model + ".gguf")
            with weight.open("rb") as w:
                if file_digest(w, "sha256").hexdigest() != WEIGHTS[model]:
                    raise ValueError("weight mismatch")
            keys = list(block)
            messages = [p.prompt(k, bodies) for k in keys]
            payload = "".join(msg.replace("\n", "~") + "\n" for msg in messages)
            run = subprocess.run([binary.resolve(), weight], input=payload, text=True,
                                 stdout=subprocess.PIPE, check=True, timeout=600)
            for key, msg, line in zip(keys, messages, run.stdout.splitlines(), strict=True):
                scores = list(map(int, line.split()))
                if len(scores) != 10:
                    raise ValueError("incomplete digit scores")
                out.writerow([*key, p.digest(msg), *scores])
            f.flush()


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
