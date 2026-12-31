"""PRE-9473. Group worlds by observations, with no path solver in generation."""
from collections import Counter, defaultdict
from itertools import product
import json

from inverse import model, solve

REGIMES = ('factual', 'paired', 'calibrated', 'noisy')


def records():
    data = {name: defaultdict(set) for name in REGIMES}
    errors = tuple(product((-1, 0, 1), repeat=4))
    for a, b, c, d in product(range(5), repeat=4):
        effect = (a-c, b-d, (b-d)-(a-c))
        for x, y in product((-1, 0, 1), repeat=2):
            obs = (a-x, b-x, c-y, d-y)
            data['factual'][obs[:2]].add(effect)
            data['paired'][obs].add(effect)
            data['calibrated'][obs+(x-y,)].add(effect)
            for i, j, k, l in errors:
                data['noisy'][a-x+i, b-x+j, c-y+k, d-y+l].add(effect)
    return data


def summarize(name, groups):
    exact, positive, negative = Counter(), Counter(), Counter()
    first = None
    discrepant = isolated = tighter = 0
    for obs, possible in groups.items():
        actual = tuple((min(v), max(v)) for v in zip(*possible))
        gap = obs[4] if name == 'calibrated' else None
        edges = model(obs[:4], error=int(name == 'noisy'), gap=gap)
        predicted, _ = solve(edges)
        if predicted != actual:
            discrepant += 1
            first = first or dict(record=obs, brute=actual, paths=predicted)
        for label, (lo, hi) in zip(('early', 'late', 'change'), actual):
            exact[label] += lo == hi
            positive[label] += lo > 0
            negative[label] += hi < 0
        x, y, z = actual
        isolated += z[0] == z[1] and x[0] != x[1] and y[0] != y[1]
        tighter += y[0]-x[1] < z[0] or y[1]-x[0] > z[1]
    return dict(records=len(groups), exact=exact, positive=positive, negative=negative,
                change_only=isolated, tighter=tighter, discrepancies=discrepant, first=first)


def run():
    return {name: summarize(name, groups) for name, groups in records().items()}


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
