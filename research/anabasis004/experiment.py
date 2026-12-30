"""Offline replay by default. Fresh measurements require explicit stages."""
import argparse
import json
from pathlib import Path
import subprocess

if __package__:
    from . import discovery as solve
else:
    import discovery as solve

HERE = Path(__file__).resolve().parent
A = ((0, 0), (0, 3), (1, 1))
B = ((0, 1), (1, 0), (1, 2), (1, 3))
EXPONENTS = (-500, -53, 0, 52, 500)
FRESH = tuple((n, d) for n in range(6, 38) for d in range(4))


def canonical(value):
    return json.dumps(value, sort_keys=True, indent=2) + "\n"


def record(path, value):
    with path.open("x") as handle:
        handle.write(canonical(value))


def measure(meter, rows):
    inputs = "".join(f"{e} {n} {d}\n" for e, n, d in rows)
    proc = subprocess.run([str(meter.resolve())], input=inputs, text=True, capture_output=True)
    lines = [list(map(int, line.split())) for line in proc.stdout.splitlines()]
    if (proc.returncode or proc.stderr or len(lines) != len(rows)
            or any(len(v) != 4 or tuple(v[:3]) != row or v[-1] not in (0, 1)
                   for v, row in zip(lines, rows))):
        raise ValueError((rows, proc.returncode, proc.stdout, proc.stderr))
    return [row[-1] for row in lines]


def forecasts(seed, answer):
    a, b = seed["a"], seed["b"]
    probe = solve.plan(a, b)["query"] + [answer]
    learned = solve.learn(a, b, probe)
    first = "".join(str(solve.polynomial(learned["coefficients"], solve.point(n, d)))
                    for n, d in FRESH)
    second = "".join(str(learned["table"][solve.point(n, d)]) for n, d in FRESH)
    if first != second:
        raise ValueError("prediction disagreement")
    return dict(seed=seed, probe=probe, model=learned,
                predictions={str(e): first for e in EXPONENTS})


def collect_seed(meter, out):
    out.mkdir()
    readings = measure(meter, [(0, n, d) for n, d in A + B])
    rows = [[n, d, v] for (n, d), v in zip(A + B, readings, strict=True)]
    seed = dict(a=rows[:len(A)], b=rows[len(A):])
    record(out / "seed.json", seed)
    design = solve.plan(seed["a"], seed["b"])
    record(out / "choice.json", design)
    value, = measure(meter, [(0, *design["query"])])
    record(out / "answer.json", value)
    record(out / "forecast.json", forecasts(seed, value))


def collect_holdout(meter, out):
    if (out / "forecast.json").read_bytes() != (HERE / "forecast.json").read_bytes():
        raise ValueError("forecast differs from original commitment")
    path = out / "observed.json"
    with path.open("x") as handle:
        ys = measure(meter, [(e, n, d) for e in EXPONENTS for n, d in FRESH])
        w = len(FRESH)
        handle.write(canonical({str(e): "".join(map(str, ys[j*w:(j+1)*w]))
                                for j, e in enumerate(EXPONENTS)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("seed", "holdout"))
    parser.add_argument("meter", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    (collect_seed if args.stage == "seed" else collect_holdout)(args.meter, args.out)
