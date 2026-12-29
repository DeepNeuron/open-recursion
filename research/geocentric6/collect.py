"""Single supervised inference run with isolated typed decoders."""
import csv
from concurrent.futures import ThreadPoolExecutor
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
    dest.mkdir()

    def run(s):
        with (dest / f"seat{s}.csv").open("x", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(p.HEADER)
            path = weights / f"{p.MODELS[s]}.gguf"
            with subprocess.Popen([binary.resolve(), path], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True) as proc:
                def request(meta, prompt):
                    proc.stdin.write(prompt.replace("\n", "~") + "\n")
                    proc.stdin.flush()
                    if not select.select([proc.stdout], [], [], 120)[0]:
                        raise TimeoutError("decoder")
                    data = proc.stdout.readline().split()
                    msg_is_note = prompt[0] == "m"
                    out.writerow(meta + data + ([""] if msg_is_note else []))
                    f.flush()
                    return data

                try:
                    p.execute(s, request)
                    proc.stdin.close()
                    if proc.wait(timeout=30):
                        raise ValueError("model exit")
                finally:
                    if proc.poll() is None:
                        proc.kill()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run, (1, 0, 2, 4, 3, 5)))


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
