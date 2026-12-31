"""Preregistered census. Enumerate labeled panels separately from count inference."""
from collections import defaultdict
from itertools import product
import json

from transport import bits, gain_map, identified, predict

N = 6
TABLES = [''.join(t) for t in product('01', repeat=4)]
PANELS = [(w, sum(t >= 2 for t in w), sum(t % 2 for t in w), w.count(3))
          for w in product(range(4), repeat=N)]


def direct(c, f):
    clean, edited = defaultdict(set), defaultdict(set)
    for w, a, b, x in PANELS:
        u = tuple(int(c[t]) for t in w)
        v = tuple(int(f[t]) for t in w)
        key = a, b, x
        clean[key].add((sum(v), sum(u), sum(i < j for i, j in zip(u, v))))
        # Replace both potential outcomes at each individual position.
        dest = edited[key]
        for i in range(N):
            u0, v0 = u[:i]+u[i+1:], v[:i]+v[i+1:]
            base, e = sum(u0), sum(v0)
            gain = sum(s < t for s, t in zip(u0, v0))
            dest.update(((e, base, gain), (e+1, base, gain+1),
                         (e, base+1, gain), (e+1, base+1, gain)))
    return clean, edited


def by_observation(rows, joint):
    out = defaultdict(set)
    for (a, b, x), values in rows.items():
        for e, v, g in values:
            out[a, b, x if joint else None, e].add((v, g))
    return out


def group_inverse(c, f, joint, exception):
    out = defaultdict(set)
    for a, b in product(range(N+1), repeat=2):
        xs = range(max(0, a+b-N), min(a, b)+1) if joint else [None]
        for x in xs:
            for e, v, g in predict(N, a, b, c, f, x, exception):
                out[a, b, x, e].add((v, g))
    return out


def summary():
    return dict(records=0, control=0, gains=0, both=0, control_only=0,
                set_errors=0, criterion_errors=0, first=None)


def unique(pairs, i):
    return len({pair[i] for pair in pairs}) == 1


def census():
    stats = {name: summary() for name in ('margins', 'joint', 'margins_one', 'joint_one')}
    lost = dict(margins=0, joint=0)
    for c, f in product(TABLES, repeat=2):
        panels = direct(c, f)
        for joint, name in ((False, 'margins'), (True, 'joint')):
            exact, relaxed = [by_observation(rows, joint) for rows in panels]
            lost[name] += sum(unique(s, 1) and not unique(relaxed[k], 1)
                              for k, s in exact.items())
            for exc, rows in enumerate((exact, relaxed)):
                r = stats[name + ('_one' if exc else '')]
                other = group_inverse(c, f, joint, exc)
                for key in sorted(rows.keys() | other.keys()):
                    a, b, x, _ = key
                    pairs, got = rows.get(key, set()), other.get(key, set())
                    u, v = unique(pairs, 0), unique(pairs, 1)
                    error = False
                    if not exc:
                        ct, ft = bits(c), bits(f)
                        error = (u, v) != tuple(identified(N, a, b, ft, t, x)
                                               for t in (ct, gain_map(ct, ft)))
                    r['set_errors'] += pairs != got
                    r['criterion_errors'] += error
                    if (pairs != got or error) and r['first'] is None:
                        r['first'] = [c, f, key, sorted(pairs), sorted(got), error]
                    if pairs:
                        r['records'] += 1
                        r['control'] += u
                        r['gains'] += v
                        r['both'] += u and v
                        r['control_only'] += u and not v
    return dict(n=N, labeled_panels=len(PANELS), map_pairs=len(TABLES)**2,
                regimes=stats, lost_gain_identification=lost)


if __name__ == '__main__':
    print(json.dumps(census(), indent=2))
