"""Fixed public replay. Only this harness knows the target and fault positions."""
import csv
import hashlib
import json
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from distrust import examine

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "agpi_zero_002" / "frozen.csv"
SHA = "fdd504e613016bd1897108ea282718c6e4b3d115e32adcc81b9e04c98ab9aa76"
A, B = 93378399, 840665463
TARGET = A+B
PAIR = [2*((A >> i) & 1) + ((B >> i) & 1) for i in range(32)]


def tables():
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != SHA:
        raise ValueError("archive changed")
    with DATA.open() as f:
        return [row["table"] for row in csv.DictReader(f)]


def trial(table, checks, faults=(), target=TARGET, trace=None):
    count = 0

    def guess(i, word):
        history = 2*PAIR[i-1] + (word >> (i-1)) if i else 0
        return int(table[4*history + PAIR[i]])

    def ask(n, prefix):
        nonlocal count
        count += 1
        reply = (target % (1 << n) == prefix) ^ (count in faults)
        if trace is not None:
            trace.append([n, prefix, reply])
        return reply

    result = examine(32, checks, guess, ask)
    if count != 32 + checks:
        raise ValueError("wrong query count")
    return result


def panel(table, checks, faults):
    flags = wrong = floor = 0
    for sites in combinations(range(1, 33+checks), faults):
        result = trial(table, checks, sites)
        flags += result.released is None
        wrong += result.released is not None and result.released != TARGET
        floor += result.minimum_errors
    runs = comb(32+checks, faults)
    return [runs, flags, runs-flags, wrong, floor]


def aggregate(records, weights):
    return {k: [sum(weights[t]*rows[k][i] for t, rows in records.items())
                for i in range(5)] for k in next(iter(records.values()))}


def measure():
    archive = tables()
    records = {t: {f"{k}/{f}": panel(t, k, f) for k in range(3) for f in range(3)}
               for t in sorted(set(archive))}
    exact = "01100110100101101001011010011001"
    if exact not in records:
        raise ValueError("missing exact control")
    attack, clean = [], []
    other = TARGET ^ (1 << 31)
    a = trial(exact, 2, (32, 33, 34), trace=attack)
    b = trial(exact, 2, target=other, trace=clean)
    if a != b or attack != clean or a.released != other:
        raise ValueError("coherent alternative failed")
    return dict(records=records, fits=aggregate(records, Counter(archive)),
                distinct=aggregate(records, dict.fromkeys(records, 1)),
                triples=panel(exact, 2, 3), identical_trace=attack, alternative=other)


if __name__ == "__main__":
    print(json.dumps(measure(), sort_keys=True, separators=(",", ":")))
