"""Synthetic observation layers and source/actor counterexamples."""
from itertools import product
import json

if __package__:
    from .orders import distances, verdicts
else:
    from orders import distances, verdicts


def histories():
    # X has the focal feature. A dominant side benefit can favor either
    # option. If a single bundle exists, compulsion is immaterial.
    for target, menu, order, extra, survives, mimic in product(
            'XY', ('X', 'Y', 'XY'), ('', 'X', 'Y'), ('', 'X', 'Y'),
            (False, True), (False, True)):
        preferred = extra or target
        used = menu if len(menu) == 1 else order or preferred
        trace = (used == 'X' and survives) or mimic
        yield dict(target=target, menu=menu, order=order, extra=extra,
                   survives=survives, mimic=mimic, bundle=preferred,
                   used=used, trace=trace)


def compatible(**facts):
    pool = [w for w in histories() if all(w[k] == v for k, v in facts.items())]
    return {k: sorted({w[k] for w in pool}) for k in ('used', 'bundle', 'target')}


def paths(edges, start='X', end='Y', seen=()):
    if start == end:
        yield frozenset()
        return
    for x, y, group in edges:
        if x == start and y not in seen+(start,):
            for tail in paths(edges, y, end, seen+(start,)):
                yield tail | {group}


def report():
    facts = dict(trace=True, used='X', menu='XY', order='', extra='')
    overlap = [('X', 'A', 'g'), ('A', 'Y', 'h'), ('X', 'B', 'h'),
               ('B', 'Y', 'k'), ('A', 'B', 'g')]
    supports = sorted(''.join(sorted(s)) for s in paths(overlap))
    # Same two records, different decision makers. Each can rank Y above X.
    actor1, actor2 = 'YXAB', 'AYXB'
    assert actor1.index('X') < actor1.index('A')
    assert actor2.index('A') < actor2.index('Y')
    assert all(p.index('Y') < p.index('X') for p in (actor1, actor2))
    return dict(
        trace_only=compatible(trace=True), no_trace=compatible(trace=False),
        confirmed=compatible(trace=True, used='X'),
        voluntary=compatible(trace=True, used='X', menu='XY', order=''),
        matched=compatible(**facts),
        remove_one={k: compatible(**{a: b for a, b in facts.items() if a != k})
                    for k in ('menu', 'order', 'extra')},
        prevention=compatible(trace=False, used='Y', menu='XY', order='', extra=''),
        repeated=len(set(paths([('X', 'Y', 'g')]*1000))),
        overlap=supports, overlap_budget=verdicts(distances((1,2,0,1,2,3))),
        cyclic=verdicts(distances((1,5,0,3,0,0))),
        pooled=verdicts(distances((1,0,0,0,2,0))),
        individuals=[actor1, actor2])


if __name__ == '__main__':
    print(json.dumps(report(), sort_keys=True, indent=2))
