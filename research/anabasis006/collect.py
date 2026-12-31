"""Single native batch into a fresh directory. Keep the first log even on failure."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

if __package__:
    from . import design
else:
    import design


def collect(folder):
    here = design.HERE
    source = design.OLD / "meter.c"
    if sha256(source.read_bytes()).hexdigest() != "faf6434fdc0aa815dec32a6516cf33d67df6e82838901ac2a21e0a6ca0e7d7e0":
        raise ValueError("changed instrument")
    frozen = (here / "forecast.json").read_bytes()
    if design.canonical(design.design()).encode() != frozen:
        raise ValueError("forecast mismatch")
    plan = json.loads(frozen)
    queries = [f"{w} {e} {x}" for w, e in plan["settings"] for x in plan["predictions"]]
    folder.mkdir()
    exe = folder / "meter"
    subprocess.run(["gcc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                    "-fno-fast-math", "-frounding-math", str(source), "-lm", "-o", str(exe)],
                   check=True)
    with (folder / "observed.txt").open("xb") as log:
        subprocess.run([str(exe)], input=("\n".join(queries)+"\n").encode(), stdout=log, check=True)


if __name__ == "__main__":
    collect(Path(sys.argv[1]).resolve())
