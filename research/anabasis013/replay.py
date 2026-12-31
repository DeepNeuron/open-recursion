"""Score the frozen tables on the archive, then challenge the reuse assumption."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json

if __package__:
    from . import reader as r, bench
else:
    import reader as r
    import bench

HERE = Path(__file__).parent


def frozen():
    data = (HERE / "frozen.json").read_bytes()
    if sha256(data).hexdigest() != "4fe60cd2aaf30c3520c6da494ac4e27fe8e98379efb349060a26f831ee9a05d5":
        raise ValueError("calibration changed")
    return {k: tuple(v[0]["table"]) for k, v in json.loads(data).items()}


def decode(words):
    return frozenset(r.contributors(3, w) for w in words)


def score(rule, table):
    counts = Counter()
    costs = Counter()
    compressed = defaultdict(set)
    failures = []
    for masks, d in bench.worlds():
        def ask(x):
            return bench.response(rule, d, x)
        archive = tuple((x, ask(x)) for x in masks)
        old = decode(r.compatible(r.atoms(3), archive))
        steps = list(r.revisit(3, table, archive, ask))
        first = decode(steps[0][1])
        compressed[tuple(sorted(old))].add(tuple(sorted(first)))
        counts["worlds"] += 1
        counts["contradiction"] += not old
        counts["old_correct"] += old == {d}
        counts["old_wrong"] += len(old) == 1 and d not in old
        counts["reopened"] += len(old) == 1 and d not in old and old < first and d in first
        counts["ambiguous"] += len(first) > 1
        counts["preserved"] += old == {d} and d in first
        for log, words in steps:
            counts["prefixes"] += 1
            support = decode(words)
            rival = bench.direct(rule, archive + log)
            if support != rival or len(words) != len(support) or d not in support:
                failures.append(["prefix", masks, d, log])
        log, words = steps[-1]
        costs[len(log)] += 1
        if decode(words) != {d}:
            failures.append(["final", masks, d])
        for x in range(8):
            counts["predictions"] += 1
            if next(iter(words))[x] != ask(x):
                failures.append(["prediction", masks, d, x])
    expanded = r.language(4, table)
    index = {r.contributors(4, word): word for word in expanded}
    if len(expanded) != 16 or len(index) != 16:
        failures.append(["width"])
    for d in range(16):
        for x in range(16):
            counts["width_checks"] += 1
            if index[d][x] != bench.response(rule, d, x):
                failures.append(["width", d, x])
            counts["outside_errors"] += index[d][x] != bench.response(rule, d, x, True)
    return dict(counts=dict(counts), costs=dict(costs), failures=failures,
                distinct_replays_per_label={str(k): len(v) for k, v in compressed.items()})


def run():
    return {k: score(k, table) for k, table in frozen().items()}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
