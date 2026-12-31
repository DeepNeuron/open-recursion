"""Decide the price-28 hardware question with explicit uncertainty."""
from collections import Counter
from heapq import heappop, heappush
from itertools import combinations
import json
from pathlib import Path
import sys

from research.hephaestus002.synth import A, B, PRICE, bit

PRICES = PRICE + (2, 2)
SITES = range(1, 10)
EXCLUDED, POSSIBLE, UNKNOWN = 'excluded', 'possible', 'unknown'


def weights(xs, size):
    if (not isinstance(xs, list) or len(xs) != size or
            any(type(n) is not int or n < 0 for n in xs)):
        raise ValueError(f'need {size} nonnegative integer weights')
    if sum(xs) == 0:
        raise ValueError('zero mass')
    return xs


def interval(xs):
    """Exact integer masses in order N, a, b, c, ab, ac, bc."""
    n, a, b, c, ab, ac, bc = weights(xs, 7)
    lo = max(0, ab + ac - a, ab + bc - b, ac + bc - c)
    hi = min(ab, ac, bc, n - a - b - c + ab + ac + bc)
    if not n or lo > hi:
        raise ValueError('inconsistent margins')
    return lo, hi


def support(e):
    """Triple status. A sample can falsify a zero but cannot establish it."""
    if e in (EXCLUDED, POSSIBLE, UNKNOWN):
        return e
    if not isinstance(e, dict) or len(e) != 1:
        raise ValueError('expected a support declaration or one evidence source')
    kind, xs = next(iter(e.items()))
    if kind == 'exact_pairs':
        lo, hi = interval(xs)
        return POSSIBLE if lo else UNKNOWN if hi else EXCLUDED
    if kind in ('exact_joint', 'sample_joint'):
        if weights(xs, 8)[7]:
            return POSSIBLE
        return UNKNOWN if kind == 'sample_joint' else EXCLUDED
    raise ValueError('unrecognized evidence kind')


def parse(profile):
    if (not isinstance(profile, dict) or set(profile) != {'complete', 'cnots', 'fanouts'}
            or profile['complete'] is not True):
        raise ValueError('require a complete menu with cnots and fanouts')
    edges, triples = set(), {}
    for name, size in [('cnots', 2), ('fanouts', 4)]:
        if not isinstance(profile[name], list):
            raise ValueError('expected a gate list')
        for row in profile[name]:
            if not isinstance(row, list) or len(row) != size:
                raise ValueError('check gate arity and evidence')
            wires = row if size == 2 else row[:3]
            if (any(type(i) is not int or i not in SITES for i in wires)
                    or len(set(wires)) != len(wires)):
                raise ValueError('expected distinct wires from 1 to 9')
            if size == 2:
                edges.add(tuple(wires))
            else:
                c, a, b, evidence = row
                g = c, min(a, b), max(a, b)
                if g in triples:
                    raise ValueError('duplicate fanout')
                triples[g] = support(evidence)
    return edges, triples


def reduction(group, edges):
    """Reverse BFS to a cheap root. Retire children before their parents."""
    for r in sorted(group):
        if PRICES[r-1] != 2:
            continue
        queue, tree = [r], []
        for t in queue:
            for c in sorted(group):
                if c not in queue and (c, t) in edges:
                    queue.append(c)
                    tree.append((c, t))
        if len(queue) == len(group):
            return r, tree[::-1]
    return None


def search(edges, triples):
    # 0 is unseen. Helpers fix the global permutation of the three groups.
    start = (0,)*7 + (1, 2)
    heap = [(0, (), start)]
    seen = set()
    contacts = sorted(g for g, status in triples.items() if status != POSSIBLE)
    while heap:
        cost, path, colors = heappop(heap)
        if colors in seen:
            continue
        seen.add(colors)
        if 0 not in colors:
            trees = [reduction({i for i in SITES if colors[i-1] == j}, edges)
                     for j in (1, 2, 3)]
            if all(trees):
                roots, folds = zip(*trees)
                return dict(min_unknown=cost, contacts=path, reads=roots,
                            reductions=sum(folds, []), colors=colors,
                            unresolved=[g for g in path if triples[g] == UNKNOWN])
            continue
        for g in contacts:
            c, a, b = g
            x, y = colors[a-1], colors[b-1]
            if colors[c-1] or not x or not y or x == y:
                continue
            nxt = colors[:c-1] + (6-x-y,) + colors[c:]
            if nxt not in seen:
                heappush(heap, (cost + (triples[g] == UNKNOWN), path + (g,), nxt))
    return None


def audit(plan):
    """Replay each shot, including each unresolved triple as a separate stress test."""
    route = list(plan['contacts']) + plan['reductions']
    panel = sum(map(bit, plan['reads']))
    events = [(-1, bit(i)) for i in (8, 9)]
    for k, g in enumerate(route):
        for size in (1, 2):
            events.extend((k, sum(map(bit, e))) for e in combinations(g, size))
    events.extend((len(route), bit(i)) for i in plan['reads'])
    stress = [(route.index(g), sum(map(bit, g))) for g in plan['unresolved']]

    def run(x, at, error):
        if at == -1:
            x ^= error
        for k, (c, *targets) in enumerate(route):
            if x & bit(c):
                for t in targets:
                    x ^= bit(t)
            if at == k:
                x ^= error
        return (x ^ (error if at == len(route) else 0)) & panel

    counts = Counter(clean=0, alarm=0, unchanged=0, wrong=0, stress_wrong=0)
    for shots, expected in [(A, panel), (B, 0)]:
        for shot in shots:
            if run(shot, -2, 0) != expected:
                raise AssertionError('incorrect clean verdict')
            counts['clean'] += 1
            for event in events:
                z = run(shot, *event)
                counts['unchanged' if z == expected else
                       'wrong' if z in (0, panel) else 'alarm'] += 1
            for event in stress:
                if run(shot, *event) == (expected ^ panel):
                    counts['stress_wrong'] += 1
    if counts['wrong'] or counts['stress_wrong'] != len(stress) * (len(A)+len(B)):
        raise AssertionError('fault certificate failed')
    return dict(counts)


def decide(profile):
    plan = search(*parse(profile))
    if plan is None:
        return dict(verdict='impossible', min_unknown=None)
    return dict(verdict='undetermined' if plan['min_unknown'] else 'feasible',
                **plan, replay=audit(plan))


def report():
    menus = json.loads(Path(__file__).with_name('menus.json').read_text())
    return {name: decide(profile) for name, profile in menus.items()}


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('expected at most one profile path')
    result = decide(json.loads(Path(sys.argv[1]).read_text())) if sys.argv[1:] else report()
    if sys.argv[1:]:
        print(json.dumps(result, indent=2))
    else:
        print('{')
        print(',\n'.join('  ' + json.dumps(k) + ': ' + json.dumps(v) for k, v in result.items()))
        print('}')
