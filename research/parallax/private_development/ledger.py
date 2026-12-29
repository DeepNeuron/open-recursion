"""Enumerate actual credits, without using the Lean threshold to classify."""
from collections import Counter
from itertools import product
import json
import sys


def ledger(schedule, moves, bonus, start):
    scores = [max(0, -start), max(0, start)]  # B, A
    for last, choice in zip(schedule, moves, strict=True):
        scores[1 - last] += 1
        scores[last] += 1 + bonus
        scores[choice] += 1
    return scores[1] - scores[0]


def classify(gaps):
    signs = {(g > 0) - (g < 0) for g in gaps}
    if signs == {1}:
        return "A"
    if signs == {-1}:
        return "B"
    if {-1, 1} <= signs:
        return "both"
    return "boundary"


def replay(emit=None):
    counts = Counter()
    rows = 0
    for n in range(7):
        paths = list(product((0, 1), repeat=n))
        for i, schedule in enumerate(paths):
            for w, z in product(range(3), range(-2, 3)):
                key = f"{n},{i},{w},{z}"
                gaps = []
                for j, moves in enumerate(paths):
                    value = ledger(schedule, moves, w, z)
                    gaps.append(value)
                    if emit:
                        emit(f"{key},{j},{value}")
                kind = classify(gaps)
                counts[kind] += 1
                rows += len(gaps)
                if emit:
                    emit(f"{key},range,{min(gaps)},{max(gaps)},{kind}")
    return {"paths": rows, "cells": sum(counts.values()), "by_cell": dict(counts)}


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), indent=2, sort_keys=True))
