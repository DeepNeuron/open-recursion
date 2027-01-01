"""Exhaustive reference using whole functions, grouped by public evidence."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from . import reader

FROZEN = "7fe41c3ea56dfe5cd9d2dd5554678291399a733bba05bec0b902dd908ff955fc"
STATES = "IJXY"
WORDS = tuple(map("".join, product(STATES, repeat=4)))


def run(rule, start, n):
    path = ""
    for _ in range(n):
        start = rule[start]
        path += start
    return path


def match(answer, paths, seen):
    # Build the bit pattern in reverse chronological order, without reader logic.
    masks = {int("".join("1" if x != y else "0" for x, y in zip(path, seen))[::-1], 2)
             for path in paths}
    if answer.paths != set(paths) or answer.masks != masks:
        raise AssertionError((answer, paths, seen))


def score(counts, answer, n):
    masks = answer.masks
    counts["cases"] += n
    counts["path"] += n * (len(answer.paths) == 1)
    counts["mask"] += n * (len(masks) == 1)
    counts["verdict"] += n * (0 not in masks or len(masks) == 1)
    counts["first"] += n * (len({m & -m for m in masks}) == 1)
    counts["final"] += n * (len({m >> 3 for m in masks}) == 1)
    counts["joint_only"] += n * (0 not in masks and
                                 all(any(m & b == 0 for m in masks) for b in (1, 2, 4, 8)))
    counts["forced_reunion"] += n * (0 not in masks and all(m < 8 for m in masks))


def audit_cell(start, record, rules, row):
    natural = Counter()
    pulses = defaultdict(Counter)
    for rule in rules:
        path = run(rule, start, 4)
        natural[path] += 1
        for first in STATES:
            pulses[first + run(rule, first, 3)][path] += 1

    # Natural path possibilities are independent of the arbitrary observed word.
    empty = len(reader.infer(start, {}, WORDS[0]).paths)
    for seen in WORDS:
        unrestricted = reader.infer(start, record, seen)
        pulse = reader.infer(start, record, seen, pulse=True)
        valid = pulses.get(seen, Counter())
        match(unrestricted, natural, seen)
        match(pulse, valid, seen)
        n, k = len(rules), valid.total()
        score(row["free"], unrestricted, n)
        row["free"]["archive_gain"] += n * (len(unrestricted.paths) == 1 < empty)
        # Realized reunions are distinct from what the evidence forces.
        row["free"]["reunions"] += sum(
            v for p, v in natural.items() if p != seen and p[-1] == seen[-1]
        )
        bad = row["invalid_pulse"]
        bad["cases"] += n - k
        if not k:
            bad["rejected"] += n
            continue
        score(row["pulse"], pulse, k)
        row["pulse"]["transport_gain"] += k * (len(pulse.paths) == 1 < len(unrestricted.paths))
        row["pulse"]["reunions"] += sum(
            v for p, v in valid.items() if p != seen and p[-1] == seen[-1]
        )
        # Some hidden laws in this very cell can violate pulse transport.
        # Subtract valid multiplicities for each possible natural path.
        invalid = natural - valid
        if len(pulse.paths) == 1:
            bad["singleton"] += n - k
            bad["wrong_singleton"] += n - k - invalid[next(iter(pulse.paths))]
        if 0 not in pulse.masks:
            bad["definite"] += n - k
            bad["wrong_verdict"] += invalid[seen]
        elif pulse.masks == {0}:
            bad["definite"] += n - k
            bad["wrong_verdict"] += n - k - invalid[seen]


def replay():
    if sha256(Path(reader.__file__).read_bytes()).hexdigest() != FROZEN:
        raise ValueError("Reader differs from preregistered freeze")
    groups = defaultdict(list)
    for word in WORDS:
        rule = dict(zip(STATES, word))
        for mask in range(16):
            record = tuple((x, rule[x]) for i, x in enumerate(STATES) if mask & (1 << i))
            groups[record].append(rule)
    kinds = ("free", "pulse", "invalid_pulse")
    rows = [{name: Counter() for name in kinds} for _ in range(5)]
    for record, rules in groups.items():
        for start in STATES:
            audit_cell(start, dict(record), rules, rows[len(record)])
    totals = {name: Counter() for name in kinds}
    for row in rows:
        for name in kinds:
            totals[name].update(row[name])
    free, pulse, bad = (totals[name] for name in kinds)
    if (free["cases"], pulse["cases"], bad["cases"]) != (4194304, 65536, 4128768):
        raise AssertionError(totals)
    return {"evidence_cells": len(groups) * 4 * len(WORDS), "totals": totals,
            "by_archive_size": rows}


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
