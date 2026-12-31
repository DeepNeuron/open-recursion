"""Direct enumeration of present requirements and reader signals."""

import json
import sys
from functools import cache
from itertools import product

OLD = (0, 0, 1, 1)
PAIRS = ((0, 1), (1, 2), (2, 3), (3, 0))
TABLES = tuple(product(range(2), repeat=4))
LABELS = ("neither", "obsolete_only", "loss_only", "both")


def bits(values):
    return sum(value << i for i, value in enumerate(values))


def recoverable(reader, old=OLD):
    # Same signal must never require two different founding outputs.
    return all(x != y or a == b for x, a in zip(reader, old, strict=True)
               for y, b in zip(reader, old, strict=True))


def evidence(reader):
    errors = tuple(x != y for x, y in zip(reader, OLD, strict=True))
    return tuple(errors[x] != errors[y] for x, y in PAIRS) + (errors[0], errors[2])


def catalog():
    # Index by the complete vector of six true audit answers, not by the log.
    predictions = []
    for reader in TABLES:
        lost = not recoverable(reader)
        answers = evidence(reader)
        by_log = [0] * 16
        for required in TABLES:
            log = bits(x != y for x, y in zip(reader, required, strict=True))
            label = (required != OLD) + 2 * lost
            yes = bits(required)
            by_log[log] = (1 << label) | ((15 - yes) << 4) | (yes << 8)
        predictions.append((answers, tuple(by_log)))
    return predictions


WORLDS = catalog()


def cost(archive, answers):
    wrong = set()
    for d, answer in zip(archive, answers, strict=True):
        if d and (d - 1) % 2 != answer:
            wrong.add((d - 1) // 2)
    return len(wrong)


@cache
def combine(survivors):
    out = [0] * 16
    for i in survivors:
        for j, code in enumerate(WORLDS[i][1]):
            out[j] |= code
    return tuple(out)


def solve(archive):
    costs = [cost(archive, answers) for answers, _ in WORLDS]
    return tuple(combine(tuple(i for i, c in enumerate(costs) if c <= k))
                 for k in range(3))


def rows():
    for archive in product(range(7), repeat=6):
        yield archive, solve(archive)


def census():
    hist = [[0] * 16 for _ in range(3)]
    hidden = [0] * 3
    perfect = [0] * 3
    violations = 0
    for _, panel in rows():
        prev = (0,) * 16
        for k, row in enumerate(panel):
            for log, code in enumerate(row):
                hist[k][code & 15] += 1
                if code == 0xff8:  # Both forced and both actions possible in every case.
                    hidden[k] += 1
                    if log == 0:
                        perfect[k] += 1
                if prev[log] & ~code:
                    violations += 1
            prev = row
    results = []
    for k, h in enumerate(hist):
        counts = {name: h[1 << i] for i, name in enumerate(LABELS)}
        counts.update(inconsistent=h[0], ambiguous=sum(h) - h[0] - sum(counts.values()))
        results.append(dict(budget=k, histogram=h, counts=counts,
                            both_without_any_action=hidden[k], of_which_perfect=perfect[k]))
    return dict(labels=LABELS, budgets=results, nesting_violations=violations)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for archive, panel in rows():
            print("".join(map(str, archive)), *(code for row in panel for code in row))
    else:
        print(json.dumps(census(), sort_keys=True, indent=2))
