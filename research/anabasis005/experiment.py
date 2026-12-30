"""Collect once per output directory. Predictions precede fresh inputs."""
import argparse
from itertools import product
import json
from pathlib import Path
import subprocess

if __package__:
    from . import infer
else:
    import infer

HERE = Path(__file__).resolve().parent
LEFT = tuple(map("".join, product("ABC", repeat=2)))
RIGHT = tuple("B" + w for w in LEFT)
LAGS = (3, 4, 8, 16, 32, 64, 128, 256)
EXHAUSTIVE = tuple(map("".join, product("ABC", repeat=5)))
TWINS = tuple(p + "A"*lag + "C" for lag in LAGS for p in ("BC", "CB"))
PANEL = EXHAUSTIVE + TWINS
SETTINGS = tuple(product((64, 32), (-60, 0, 60)))


def canonical(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def save(path, value):
    with path.open("x") as f:
        f.write(canonical(value))


def measure(exe, directory, name, queries):
    lines = [f"{width} {e} {word}" for width, e, word in queries]
    with (directory / (name + ".txt")).open("x") as log:
        subprocess.run([str(exe.resolve())], text=True, stdout=log,
                       input="\n".join(lines) + "\n", check=True)
    raw = (directory / (name + ".txt")).read_text().splitlines()
    answers = []
    for key, row in zip(lines, raw, strict=True):
        prefix, bits = row.rsplit(" ", 1)
        if key != prefix or set(bits) - set("01") or len(bits) != len(key.split()[-1]):
            raise ValueError("invalid reading")
        answers.append(bits)
    return answers


def forecast(records):
    if set(records) != set(LEFT + RIGHT):
        raise ValueError("unexpected seed keys")
    learned = infer.learn({w: records[w] for w in LEFT}, {w: records[w] for w in RIGHT})
    return dict(model=learned, settings=SETTINGS, shared_forecast=[
        infer.run(learned["machine"], w) for w in PANEL])


def seed(exe, directory):
    directory.mkdir()
    words = LEFT + RIGHT
    answers = measure(exe, directory, "seed", [(64, 0, w) for w in words])
    records = dict(zip(words, answers, strict=True))
    save(directory / "seed.json", records)
    save(directory / "forecast.json", forecast(records))


def holdout(exe, directory):
    for f in ("seed.json", "forecast.json"):
        if (directory / f).read_bytes() != (HERE / f).read_bytes():
            raise ValueError("different from original " + f)
    queries = [(width, e, w) for width, e in SETTINGS for w in PANEL]
    raw = measure(exe, directory, "holdout", queries)
    n = len(PANEL)
    # One bit string per setting in panel order. Word lengths delimit traces.
    rows = {"%d/%d" % key: "".join(raw[i*n:(i+1)*n]) for i, key in enumerate(SETTINGS)}
    save(directory / "observed.json", rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=("seed", "holdout"))
    ap.add_argument("meter", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    (seed if args.stage == "seed" else holdout)(args.meter, args.output)
