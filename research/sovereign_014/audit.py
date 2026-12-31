"""Frozen correspondence generator, independent partition audit and canaries."""
from collections import Counter
from itertools import product
import json
from pathlib import Path

if __package__:
    from .discover import discover, encode
else:
    from discover import discover, encode

ROOT = Path(__file__).parent
MENU = json.loads((ROOT / 'menu.json').read_text())


def calibration(shift=True, mirror=True, stationary=False):
    for row in product(range(-1, 2), repeat=3):
        if stationary and len(set(row)) > 1:
            continue
        if shift:
            yield row, tuple(x+2 for x in row)
        if mirror:
            yield row, tuple(-x for x in row)


def audit_grid():
    grid = MENU['audit']
    lo, hi = grid['steps_each_inclusive']
    steps = range(lo, hi+1)
    for x, y, a, k in product(steps, steps, grid['origins'], grid['signs']):
        yield (a, a+k*x, a+k*(x+y))


def orbit(row):
    a, b, c = row
    return min((b-a, c-b), (a-b, b-c))


def collisions(keys):
    return sum(n*(n-1)//2 for n in Counter(keys).values())


def audit(fn):
    records = list(audit_grid())
    truth = list(map(orbit, records))
    code = list(map(fn, records))
    both = collisions(zip(truth, code))
    result = dict(records=len(records), pairs=len(records)*(len(records)-1)//2,
                  orbits=len(set(truth)), codes=len(set(code)),
                  splits=collisions(truth)-both, merges=collisions(code)-both)
    for key, source, target in [('split', truth, code), ('merge', code, truth)]:
        seen = {}
        for i, group in enumerate(source):
            j = seen.setdefault(group, i)
            if target[i] != target[j]:
                result[key] = [records[j], records[i]]
                break
    return result


def run():
    pairs = list(calibration())
    report = {}
    for name, data, options in [
        ('full', pairs, {}), ('compressed', pairs, dict(compressed=True)),
        ('linear only', pairs, dict(linear=True)),
        ('no mirror pairs', calibration(mirror=False), {}),
        ('no shift pairs', calibration(shift=False), {}),
        ('stationary calibration', calibration(stationary=True), {}),
        ('one false pair', pairs + [((0, 0, 0), (0, 1, 2))], {}),
    ]:
        rank, basis = discover(data, **options)
        report[name] = dict(rank=rank, basis=basis,
                            **audit(lambda r: encode(basis, r)))
    report['constant'] = audit(lambda r: 0)
    report['both step lengths'] = audit(lambda r: tuple(map(abs, orbit(r))))
    return report


def challenges():
    """Each pair compares physical truth to what reached the observer."""
    basis = discover(calibration(), compressed=True)[1]
    cases = [
        ('reference', (0, 2, 3), (0, 2, 3), (8, 6, 5), True),
        ('turn', (0, 2, 3), (0, 2, 1), (0, 2, 1), True),
        ('clipping', (0, 1, 1), (0, 1, 2), (0, 1, 1), False),
        ('time reversal', (0, 2, 3), (0, 2, 3), (3, 2, 0), False),
        ('unit change', (0, 2, 3), (0, 2, 3), (0, 4, 6), False),
        ('frame drift', (0, 0, 0), (0, 1, 2), (0, 0, 0), False),
        ('independent offsets', (0, 2, 1), (4, 9, 7), (0, 2, 1), False),
        ('stop', (1, 1, 1), (1, 1, 1), (0, 0, 0), True),
        ('zero first step', (0, 0, 3), (0, 0, 3), (2, 2, -1), True),
        ('zero last step', (0, 3, 3), (0, 3, 3), (2, -1, -1), True),
        ('huge origin', (0, 2, 1), (0, 2, 1), (10**30, 10**30-2, 10**30-1), True),
    ]
    result = []
    for name, first, physical, received, trusted in cases:
        a, b = encode(basis, first), encode(basis, received)
        truth = orbit(first) == orbit(physical)
        result.append(dict(name=name, first=first, second=physical, received=received,
                           original=a, observed=b, same=truth, predicted=a == b,
                           wrong=(a == b) != truth,
                           with_disclosure=('same' if a == b else 'different')
                           if trusted else 'withhold'))
    return result


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
