"""Rebuild prompts and score announced mappings independently of the sampler."""
import argparse
from collections import Counter
import json
from pathlib import Path

from . import protocol as p


def replay(path):
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    by_key = {}
    for (seat, i, n), row in zip(p.schedule(), rows, strict=True):
        meta, _ = p.job(seat, i, n)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in meta.items()):
            raise ValueError("Unbound response")
        if any(type(row.get(k)) is not int or row[k] < 0 for k in ("ms", "in_tokens", "out_tokens")):
            raise ValueError("Invalid usage")
        if row.get("answer") not in p.MAPS:
            raise ValueError("Invalid permutation")
        by_key[seat, i, n] = row["answer"]
    return by_key, {k: sum(row[k] for row in rows) for k in ("in_tokens", "out_tokens", "ms")}


def correct(i, code):
    return p.fits(code, p.table(p.TASKS[i], p.PROBES + p.HELD))


def held(i, code):
    left, right = p.table(p.TASKS[i], p.HELD)
    return sum(x == y for g, k in zip("AOX", code, strict=True)
               for x, y in zip(left[g], right[k], strict=True))


def vote(answers):
    counts = Counter(answers)
    return max(answers, key=counts.get)


def summarize(book, n):
    indices = range(len(p.TASKS))
    ballots = [[book[s, i, n] for s in p.SEATS] for i in indices]
    decisions = [vote(row) for row in ballots]
    valid = [p.survivors(task, n) for task in p.TASKS]
    if any(len(v) != (6, 2, 1)[n] for v in valid):
        raise ValueError("Unexpected ambiguity")
    ok = [[correct(i, a) for a in row] for i, row in enumerate(ballots)]
    return dict(
        correct=sum(map(sum, ok)),
        by_role={s: sum(row[j] for row in ok) for j, s in enumerate(p.SEATS)},
        by_polarity=[sum(map(sum, ok[k:k+6])) for k in (0, 6)],
        violations=sum(a not in valid[i] for i, row in enumerate(ballots) for a in row),
        held=sum(held(i, a) for i, row in enumerate(ballots) for a in row),
        paired=sum(x and y for i in range(6) for x, y in zip(ok[i], ok[i+6], strict=True)),
        distinct=sorted({a for i, row in enumerate(ballots) for a in row if correct(i, a)}),
        plurality=sum(correct(i, a) for i, a in enumerate(decisions)),
        answers=dict(Counter(a for row in ballots for a in row)),
        consistent_choices=len(valid[0]),
        expected_uniform_consistent=72 // len(valid[0]),
    )


def score(path=p.HERE / "calls.jsonl"):
    book, usage = replay(path)
    arms = [summarize(book, n) for n in range(3)]
    win = arms[2]["correct"] > max(a["correct"] for a in arms[:2])
    return dict(outcome="supports" if win else "refutes", arms=arms, usage=usage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))
