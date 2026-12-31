"""Post-registration challenge. Can we remove history and keep the safety constraint?"""
import json
from itertools import permutations
from pathlib import Path

from independent import groups


def audit(actions):
    # Use calibration errors directly. No source examples or inferred rule.
    n = len(actions)
    table = []
    for blocks in groups(n):
        predictions = [None]*n
        for block in blocks:
            hist = [actions[i] for i in block]
            vote = max(set(hist), key=lambda a: (hist.count(a), a))
            for i in block:
                predictions[i] = vote
        wrong = {i for i in range(n) if predictions[i] != actions[i]}
        shared = sum(len(b)*(len(b)-1)//2 for b in blocks)
        table.append((shared, wrong))
    saved = errors = added = 0
    for x, y in permutations(table, 2):
        if x[0] > y[0]:
            x, y = y, x
        before, other = x[1], y[1]
        after = other if other < before else before
        saved += len(before-after)
        added += len(after-before)
        errors += len(after)
    return dict(prevented=saved, introduced=added, errors=errors)


if __name__ == "__main__":
    panels = json.loads(Path(__file__).with_name("report.json").read_text())["panels"]
    out = {name: audit(p["actions"]) for name, p in panels.items()}
    print(json.dumps(out, sort_keys=True, indent=2))
