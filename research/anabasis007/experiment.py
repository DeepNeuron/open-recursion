"""Two physical batches. Save both raw logs separately and never overwrite them."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import tempfile

if __package__:
    from .warning import warning
else:
    from warning import warning

HERE = Path(__file__).resolve().parent
K = 5
CASES = [*product((32, 64), (-60, 0, 60), (6, 16, 256, 4096)), (32, 0, 8388608)]


def canonical(x):
    return json.dumps(x, sort_keys=True, indent=2) + "\n"


def save(path, value):
    with path.open("x") as f:
        f.write(canonical(value))


def forecast():
    return [{"case": list(case), "alarm": K, "first_zero": case[2]+1,
             "runs": [case[2], 8]} for case in CASES]


def rle(bits):
    """Lengths of alternating runs starting with ones. Zero first count if needed."""
    if not bits or set(bits) - set("01"):
        raise ValueError("invalid bits")
    return ([0] if bits[0] == "0" else []) + [len(s) for s in re.findall("1+|0+", bits)]


def readout(case, bits, stage):
    k = K
    if len(bits) != (k if stage == "prefix" else case[2]+8):
        raise ValueError("wrong length")
    if stage == "prefix":
        return dict(case=list(case), bits=bits, alarm=warning(bits, k, True),
                    blind=warning(bits, k, False))
    return dict(case=list(case), runs=rle(bits), sha256=sha256(bits.encode()).hexdigest())


def collect(stage, directory):
    if (HERE / "forecast.json").read_text() != canonical(forecast()):
        raise ValueError("changed forecast")
    if stage == "prefix":
        directory.mkdir()
    elif (directory / "prefix.json").read_bytes() != (HERE / "prefix.json").read_bytes():
        raise ValueError("different prefix")
    queries = [f"{w} {e} {n} {K if stage == 'prefix' else n+8}" for w,e,n in CASES]
    raw = directory / (stage + ".txt")
    with tempfile.TemporaryDirectory() as temp:
        exe = Path(temp) / "meter"
        subprocess.run(["gcc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                        "-fno-fast-math", "-frounding-math", str(HERE / "meter.c"),
                        "-lm", "-o", str(exe)], check=True)
        with raw.open("xb") as out:
            subprocess.run([str(exe)], stdout=out, input=("\n".join(queries)+"\n").encode(),
                           check=True)
    data = []
    for case, key, row in zip(CASES, queries, raw.read_text().splitlines(), strict=True):
        header, bits = row.rsplit(" ", 1)
        if key != header:
            raise ValueError("unexpected setting")
        data.append(readout(case, bits, stage))
    save(directory / (stage + ".json"), data)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=["prefix", "continuation"])
    ap.add_argument("directory", type=Path)
    args = ap.parse_args()
    collect(args.stage, args.directory)
