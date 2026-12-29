"""Two physical interventions on a finite grid. Every compatible law gets a turn."""
import json
from functools import lru_cache
from pathlib import Path

from ..benchmark import MODELS, SEATS
from ..p020.laws import GRID, catalogue
from ..benchmark import digest as hash_bytes

HERE = Path(__file__).resolve().parent
ARMS = ("formulas", "predictions")
ORDERS = ("forward", "reverse")
# (observed settings, observed Y-X, accessible interventions). All others stay sealed.
CASES = {
    "linked": ((0, 1, 2, 12, 13, 14, 24, 25, 26), (-1, -1, -1, 0, 0, 0, 1, 1, 1),
               (8, 19, 3, 22, 16, 23, 17, 9, 18, 4)),
    "gated": ((0, 1, 2, 12, 13, 14, 24, 25, 26), (1, 0, -1, 0, 0, 0, -1, 0, 1),
              (8, 19, 3, 22, 16, 23, 17, 9, 18, 4)),
    "product": ((2, 6, 10, 12, 13, 14, 16, 18, 26), (1, -1, 0, 0, 0, 0, 0, -1, 1),
                (24, 4, 17, 21, 22, 23, 1, 0, 5, 9)),
    "squared": ((0, 2, 4, 10, 13, 16, 22, 24, 26), (1, -1, 0, 0, 0, 0, 0, -1, 1),
                (8, 19, 1, 23, 15, 25, 17, 9, 18, 3)),
    "balance": ((5, 7, 11, 13, 15, 19, 21), (0, 0, 0, 0, 0, 0, 0),
                (6, 10, 24, 1, 26, 23, 14, 0, 3, 25)),
    "curve": ((12, 13, 14, 18, 19, 20, 24, 25, 26), (0, 0, 0, 2, 2, 2, 0, 0, 0),
              (5, 16, 0, 22, 10, 23, 11, 6, 15, 1)),
}


@lru_cache(maxsize=1)
def symbols():
    result = {}
    for expr, vector in sorted(catalogue().items(), key=lambda item: (len(item[0]), item[0])):
        result.setdefault(vector, expr)
    return result


def fit(readings):
    """Return one representative per distinct function agreeing with all readings."""
    return tuple(v for v in symbols() if all(v[i] == y for i, y in readings))


@lru_cache(maxsize=None)
def candidates(case):
    observed, residuals, _ = CASES[case]
    return fit(tuple(zip(observed, residuals, strict=True)))


def holdout(case):
    observed, _, pool = CASES[case]
    return tuple(i for i in range(len(GRID)) if i not in observed and i not in pool)


def split(vectors, point):
    return {y: tuple(v for v in vectors if v[point] == y)
            for y in sorted({v[point] for v in vectors})}


def digest(data):
    return hash_bytes(json.dumps(data, separators=(",", ":"), sort_keys=True).encode())


def panel_hash():
    return digest([GRID, CASES, {c: candidates(c) for c in CASES}])


def options(case, order):
    pool = CASES[case][2]
    return dict(zip("ABCDEFGHIJ", pool if order == "forward" else pool[::-1], strict=True))


def job(arm, order, case, seat, previous=None):
    """Make a fresh decision from only the current public evidence and feasible settings."""
    pool = options(case, order)
    live = candidates(case)
    prior = "Two measurements left. Plan for a second choice after the reading."
    stage = "first"
    if previous is not None:
        label, y = previous
        point = pool.pop(label)
        live = split(live, point)[y]
        prior = f"First run {label} at {GRID[point]} measured S={y}. One measurement left."
        stage = f"after-{label}-{y}"
    if order == "reverse":
        live = live[::-1]
    lines = ["A material follows Y=X+S(A,B,C). Symbolic search found these equally likely "
             "laws for S consistent with all readings. Exactly one is true.",
             " | ".join(symbols()[v] for v in live), prior,
             "Pick the next experiment to maximize the chance of identifying the exact law "
             "by the end. A useful setting makes rival laws predict different S values.",
             "Run (A,B,C)" + (" : predicted S for each law above, in order"
                              if arm == "predictions" else "")]
    for label, i in pool.items():
        line = f"{label} {GRID[i]}"
        if arm == "predictions":
            line += " : " + " ".join(str(v[i]) for v in live)
        lines.append(line)
    lines.append("Return only the run letter.")
    system = f"You are the {seat} experimentalist in a simulated physics lab."
    messages = [dict(role="system", content=system), dict(role="user", content="\n".join(lines))]
    grammar = "root ::= [" + "".join(pool) + "]\n"
    meta = dict(id="/".join((arm, order, case, seat, stage)), seat=seat,
                model=MODELS[SEATS.index(seat)], input=digest([messages, grammar]))
    return meta, messages, grammar


def run(ask):
    """Commit each root before branching. A shared history gets exactly one decision."""
    policies = {}
    for arm in ARMS:
        for order in ORDERS:
            for case in CASES:
                pool = options(case, order)
                for seat in SEATS:
                    key = arm, order, case, seat
                    label = ask(*job(*key))
                    if label not in pool:
                        raise ValueError("Invalid first experiment")
                    first = pool[label]
                    second = {}
                    for y, live in split(candidates(case), first).items():
                        if len(live) > 1:
                            choice = ask(*job(*key, (label, y)))
                            if choice not in pool or choice == label:
                                raise ValueError("Invalid second experiment")
                            second[y] = pool[choice]
                    policies[key] = (first, second)
    return policies


def replay(path=HERE / "calls.jsonl"):
    records = iter(json.loads(line) for line in Path(path).read_text().splitlines())
    usage = dict(calls=0, ms=0, in_tokens=0, out_tokens=0)

    def read(expected, messages, grammar):
        row = next(records, None)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("Missing or mismatched response")
        for k in ("ms", "in_tokens", "out_tokens"):
            if type(row.get(k)) is not int or row[k] < 0:
                raise ValueError("Invalid usage")
            usage[k] += row[k]
        usage["calls"] += 1
        return row["answer"]

    policies = run(read)
    end = object()
    if next(records, end) is not end:
        raise ValueError("Surplus records")
    return policies, usage
