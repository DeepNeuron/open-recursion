"""Print every compatible present rule and reader for a four-case archive."""

import argparse

from worlds import LABELS, OLD, TABLES, bits, evidence, recoverable, solve


def render(xs):
    return "".join(map(str, xs))


def explain(archive, log, budget):
    expected = solve(archive)[budget][bits(log)]
    support = 0
    print("Reader | Required | Diagnosis | Sources contradicted")
    for reader in TABLES:
        excluded = {"ABC"[(d - 1) // 2] for d, v in zip(archive, evidence(reader), strict=True)
                    if d and (d - 1) % 2 != v}
        if len(excluded) > budget:
            continue
        now = tuple(x ^ y for x, y in zip(reader, log, strict=True))
        label = int(now != OLD) + 2 * int(not recoverable(reader))
        print(render(reader), render(now), LABELS[label], "".join(sorted(excluded)) or "-", sep=" | ")
        support |= (1 << label) | ((15 - bits(now)) << 4) | (bits(now) << 8)
    if support != expected:
        raise RuntimeError("enumeration and replay disagree")
    if not support:
        print("Inconsistent archive")
        return
    print("Possible diagnoses", [name for i, name in enumerate(LABELS) if support & (1 << i)])
    choices = [[b for b in (0, 1) if support & (1 << (4 + 4*b + i))] for i in range(4)]
    print("Required actions by case", choices)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="six report digits from 0 to 6")
    parser.add_argument("log", help="four mismatch bits in case order")
    parser.add_argument("budget", type=int, choices=(0, 1, 2))
    args = parser.parse_args()
    if len(args.archive) != 6 or set(args.archive) - set("0123456"):
        parser.error("archive must be six digits from 0 to 6")
    if len(args.log) != 4 or set(args.log) - set("01"):
        parser.error("log must be four bits")
    explain(tuple(map(int, args.archive)), tuple(map(int, args.log)), args.budget)
