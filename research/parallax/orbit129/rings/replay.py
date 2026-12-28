"""Replay the frozen schedules, or cross-check fresh LeanDuet data against #340."""
import importlib.util
import json
from pathlib import Path
import sys

from .extract import BATCHES, HERE, PANEL, digest
from .schedule import census, direct_schedule, lifted_cycle, quotient_order, subsets

PIN_340 = 'c3e2e4cec26948bf44c9f089f9b3207bff7ae867becc2c76f73baf4a3a083d19'
EXPECTED = dict(triangle=[2, 0, 1], reverseRing=[1, 2, 0], broken=[0, 0, 1],
                shortcut=[1, 0, 1], square=[3, 0, 1, 2])


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def recover(ctx, g):
    """Use the ordered finish ports as anchors. Ignore event enumeration order."""
    require(ctx['source']['sha256'] == PANEL and not ctx['axioms']
            and ctx['proofStatus'] == 'lean_checked_no_axioms', 'proof')
    require(g['status'] == 'projected' and g['profile'] == 'proof-ports-v1', 'projection')
    table = {r['id']: r for r in g['events']}
    free = g['interface']
    require(len(free) == len(set(free)) == 8 and not table.keys() & set(free), 'interface')
    require([b['id'] for b in ctx['bindings'][:8]] == free, 'binding identity')

    def arguments(key, slot, arity):
        e = table[key]
        ps = e['inputs']
        require(e['kind'] == 'application' and e['reference'] is None, 'application')
        require([(p['status'], p['role'], p['index']) for p in ps] ==
                [('present', 'head', None)] +
                [('present', 'argument', i) for i in range(arity)], 'ordered ports')
        require(ps[0]['producer'] == free[slot], 'rule')
        return [p['producer'] for p in ps[1:]]

    n = (len(g['events']) - 1) // 2
    finish = arguments(g['root'], 7, 2*n)
    require(len(table) == len(g['events']) == len(set(finish)) + 1 == 2*n+1
            and set(finish) == table.keys() - {g['root']}, 'event coverage')
    starts, ends = finish[::2], finish[1::2]
    sources = []
    for u, v in zip(starts, ends, strict=True):
        require(arguments(u, 5, 1) == [free[4]], 'seed premise')
        first, second = arguments(v, 6, 2)
        require(first == u, 'region edge')
        sources.append(starts.index(second))
    return sources, list(zip(starts, ends, strict=True))


def native_verdict(batch, g, pairs, chosen):
    edits = [(set(pairs[i]), list(pairs[i])) for i in chosen]
    try:
        views, order = batch(g, edits)
    except ValueError as exc:
        if str(exc) != 'joint cycle':
            raise
        return False
    require(len(views) == len(chosen) and order[-1] == g['root'], 'batch')
    for view, (_, outputs) in zip(views, edits, strict=True):
        require(tuple(outputs) == view['origins'], 'output identity')
        for use, route in zip(view['consumers'], view['routes'], strict=True):
            require(view['origins'][route] == use['producer'], 'exterior routing')
    return True


def capture(folder, checker):
    require(digest(checker) == PIN_340, 'expected the published #340 cut.py')
    spec = importlib.util.spec_from_file_location('external_cut', checker)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases, hashes = {}, {}
    for i, names in enumerate(BATCHES):
        raw, ports = [folder / f'{s}{i}.json' for s in ('raw', 'ports')]
        hashes.update({p.name: digest(p) for p in (raw, ports)})
        rows = json.loads(raw.read_bytes())['cases']
        batch = json.loads(ports.read_bytes())
        require(tuple(r['label'] for r in rows) == names and set(batch) == set(names), 'batch')
        for r in rows:
            name = r['label']
            g = batch[name]
            sources, pairs = recover(r['context'], g)
            failures = [list(s) for s in subsets(range(len(pairs)))
                        if not native_verdict(module.batch, g, pairs, s)]
            cases[name] = dict(sources=sources, failed340=failures, assertion=g['assertionGraph'])
    return dict(cases=cases, sha256=hashes)


def check(data):
    require(digest(HERE / 'Panel.lean') == PANEL, 'changed panel')
    require(set(data['cases']) == set(EXPECTED), 'missing case')
    tested = rejected = 0
    for name, row in data['cases'].items():
        sources = row['sources']
        require(sources == EXPECTED[name], 'wrong incidence')
        n = len(sources)
        pairs = [(i, n+i) for i in range(n)]
        edges = pairs + [(j, n+i) for i, j in enumerate(sources)]
        failures = []
        for chosen in subsets(range(n)):
            edits = [pairs[i] for i in chosen]
            safe = quotient_order(2*n, edges, edits) is not None
            direct = direct_schedule(2*n, edges, edits) is not None
            if name == 'shortcut':
                expected = not {0, 1} <= set(chosen)
            else:
                expected = name == 'broken' or len(chosen) < n
            require(safe == direct == expected == (not lifted_cycle(2*n, edges, edits)),
                    (name, chosen))
            if not safe:
                failures.append(list(chosen))
                rejected += 1
            tested += 1
        require(failures == row['failed340'], 'published checker disagrees')
    return tested, rejected


def main(args):
    frozen = json.loads((HERE / 'observations.json').read_bytes())
    if args:
        require(len(args) == 2, 'expected extraction folder and pinned cut.py')
        require(capture(*(Path(a) for a in args)) == frozen, 'fresh capture changed')
    print('subsets tested, rejected:', check(frozen))
    print('smallest failing family (None means safe):', census())


if __name__ == '__main__':
    main(sys.argv[1:])
