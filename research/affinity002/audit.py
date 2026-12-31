"""Exact cell comparisons. Run as a script from this directory."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
import json

from machine import CHANNELS, PAIRS, diagnose, intervals, prepare


def incidence(rows):
    # A channel is a column of participation bits. Keep zero columns too.
    return tuple(sorted(sum(1 << t for t, group in enumerate(rows) if i in group)
                        for i in CHANNELS))


@lru_cache(None)
def features(trace):
    rows = tuple(pool for _, pool in trace)
    return dict(length=len(rows), sizes=tuple(sorted(map(len, rows))),
                unordered=min(incidence(p) for p in permutations(rows)),
                ordered=incidence(rows), raw=trace)


def rate(a, b):
    n, m = a.total(), b.total()
    return Fraction(sum(max(a[k]*m, b[k]*n) for k in a.keys() | b.keys()), 2*n*m)


def transfer(a, b, new_a, new_b):
    """One fixed lookup rule. Give half credit to unseen cells and ties."""
    def sign(k):
        d = a[k]*b.total() - b[k]*a.total()
        return (d > 0) - (d < 0)

    def credit(hist, label):
        return Fraction(sum((1 + label*sign(k))*v for k, v in hist.items()), 2*hist.total())

    return (credit(new_a, 1) + credit(new_b, -1)) / 2


def census(ring):
    menu = intervals(ring)
    normal = (0,)*6
    arms = ['do', 'watch', 'read', 'matched_watch', 'matched_read']
    dist = {arm: Counter() for arm in arms}
    for demo, prior, f in product(PAIRS, PAIRS, CHANNELS):
        fits = set(prior).isdisjoint(demo)
        for medium in ['watch', 'read', 'do']:
            if medium == 'do' and not fits:
                continue
            memory = prepare(normal, prior, demo, medium)
            outcome = diagnose(normal, f, memory, menu)
            dist[medium][outcome] += 1
            if fits and medium != 'do':
                dist['matched_'+medium][outcome] += 1

    # Exhaust every baseline. Compare each representation with directly
    # reading the union, and the actual noisy-looking parity with membership.
    cases = bad_formats = changed = 0
    unions = {tuple(sorted(set(d) | set(p))) for d in PAIRS for p in PAIRS}
    reference = {(u, f): diagnose(normal, f, {i: 0 for i in u}, menu)
                 for u, f in product(unions, CHANNELS)}
    for bits in product((0, 1), repeat=6):
        for d, p in product(PAIRS, repeat=2):
            expect = {i: bits[i] for i in p + d}
            for medium in ['watch', 'read', 'do']:
                if medium == 'do' and not set(p).isdisjoint(d):
                    continue
                cases += 1
                bad_formats += prepare(bits, p, d, medium) != expect
        for u, f in reference:
            trial = diagnose(bits, f, {i: bits[i] for i in u}, menu)
            changed += trial != reference[u, f]

    def project(arm, view):
        h = Counter()
        for (trace, _), count in dist[arm].items():
            h[features(trace)[view]] += count
        return h

    measures = {}
    for arm, counts in dist.items():
        solved = sum(v for (_, remaining), v in counts.items() if len(remaining) == 1)
        measures[arm] = dict(cases=counts.total(), solved=solved,
                             resolution=str(Fraction(solved, counts.total())))
    views = {}
    for key in ['length', 'sizes', 'unordered', 'ordered', 'raw']:
        scores = {arm: str(rate(project('do', key), project(arm, key)))
                  for arm in arms if arm != 'do'}
        views[key] = scores
    ordered = {arm: project(arm, 'ordered') for arm in ['do', 'watch']}
    table = [{'columns': k, 'do': ordered['do'][k], 'watch': ordered['watch'][k]}
             for k in sorted(ordered['do'].keys() | ordered['watch'].keys())]
    result = dict(arms=measures, accuracy=views, cells=table,
                  baseline_trials=64*len(reference), baseline_mismatches=changed,
                  format_checks=cases, format_mismatches=bad_formats,
                  matched_equal=all(dist['do'] == dist[a] for a in arms[3:]),
                  read_watch_equal=dist['read'] == dist['watch'])
    return result, ordered


def run():
    ring, base = census(True)
    line, new = census(False)
    held = transfer(base['do'], base['watch'], new['do'], new['watch'])
    return dict(ring=ring, line=line, ordered_ring_to_line=str(held))


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
