"""Exploratory follow-ups using the same tables. No held-out claims."""
from itertools import product
from collections import Counter
import json
if __package__:
    from . import synthesis as s
else:
    import synthesis as s


def run():
    counts = Counter()
    bases = list(s.bases(3))
    for f in product((-1, 1), repeat=8):
        a = s.transform(f)
        optimum = s.best(a, bases)['score']
        for name, depth, compound in [('two', 2, False), ('atomic', 1, True),
                                      ('both', 2, True)]:
            fit = s.synthesize(f, depth, compound)[-1]
            counts[name] += int(fit['score'] == optimum)
        # Reachability without the requirement of monotone improvement.
        seen = set()
        frontier = {(1, 2, 4)}
        while frontier:
            seen |= frontier
            frontier = {v for b in frontier for v in s.neighbors(b)
                        if v not in seen and s.evaluate(a, v) is not None}
        counts['reachable'] += int(s.best(a, seen)['score'] == optimum)
        counts['isolated'] += int(len(seen) == 1)
    return dict(counts)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))
