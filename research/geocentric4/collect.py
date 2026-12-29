"""One fixed inference panel. No network, command execution or model-generated code."""
import csv
from hashlib import file_digest
from pathlib import Path
import select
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
        for s, model in enumerate(p.MODELS):
            with subprocess.Popen([binary.resolve(), weights / f"{model}.gguf"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
                def request(meta, prompt):
                    proc.stdin.write(prompt.replace("\n", "~") + "\n")
                    proc.stdin.flush()
                    if not select.select([proc.stdout], [], [], 120)[0]:
                        raise TimeoutError("decoder")
                    data = proc.stdout.readline().split()
                    out.writerow(meta + data)
                    f.flush()
                    return data

                try:
                    p.play(s, request)
                    proc.stdin.close()
                    if proc.wait(timeout=30):
                        raise ValueError("model exit")
                finally:
                    if proc.poll() is None:
                        proc.kill()


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
