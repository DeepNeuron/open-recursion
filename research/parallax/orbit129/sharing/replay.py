"""Replay the finite comparison or check a new capture against the frozen one."""
from collections import defaultdict
from itertools import permutations, product
import json
from pathlib import Path
import sys

from ..comparison.compare import Graph, Node, canonical
from .extract import BATCHES, BOUNDARY, HERE, PANEL, digest


def require(ok, message):
    if not ok:
        raise ValueError(message)


def partition(uses, anchors=()):
    """Restricted growth string on aligned anchor sites followed by uses."""
    table = {}
    return tuple(table.setdefault(x, len(table)) for x in (*anchors, *uses))


def overlap(left, right):
    """Return class links. Each input uses the SAME source namespace here."""
    def blocks(row):
        return {x: i for i, x in enumerate(dict.fromkeys(row))}
    a, b = blocks(left), blocks(right)
    return tuple(sorted((a[x], b[x]) for x in a.keys() & b.keys()))


def direct(word, size, fixed):
    """Oracle: try every permutation of the alphabet fixing initial symbols."""
    return min(tuple(p[x] for x in word) for p in permutations(range(size))
               if p[:fixed] == tuple(range(fixed)))


def exhaustive():
    cases = pairs = 0
    for n, fixed in product(range(6), range(4)):
        rows = [(partition(w, range(fixed)), direct(w, 3, fixed))
                for w in product(range(3), repeat=n)]
        cases += len(rows)
        for (a, b), (c, d) in product(rows, repeat=2):
            require((a == c) == (b == d), (n, fixed, a, b, c, d))
            pairs += 1
    return cases, pairs


def graph_key(word, anchored):
    # The two seed applications have identical heads and hypotheses.
    # Colour the first definition only in the explicitly anchored comparison.
    seeds = [Node(str(i), 'X', 'marked' if anchored and i == 0 else 'seed')
             for i in range(2)]
    join = Node('y', 'Y', 'join', tuple((str(i), str(x)) for i, x in enumerate(word)))
    end = Node('end', 'Y ∧ Y', 'And.intro', (('2', 'y'), ('3', 'y')))
    return canonical(Graph('end', (*seeds, join, end)))[0]


def compact(ctx, g, inspect_cut):
    require(ctx['source']['sha256'] == PANEL and not ctx['axioms']
            and ctx['proofStatus'] == 'lean_checked_no_axioms', 'source or proof')
    require(g['status'] == 'projected' and g['profile'] == 'proof-ports-v1', 'projection')
    bs = ctx['bindings']
    require([b['slot'] for b in bs] == list(range(9))
            and g['interface'] == [b['id'] for b in bs[:6]], 'interface')
    x, z, y = [b['definition'] for b in bs[6:]]
    root = g['root']
    events = {e['id']: e for e in g['events']}
    require(len(events) == len(g['events']) == 4 and set(events) == {x, z, y, root},
            'occurrence coverage')
    ports = {}
    for key, indices in ((x, [None, 0]), (z, [None, 0]), (y, [None, 0, 1, 2, 3]),
                         (root, [2, 3])):
        e = events[key]
        require(e['kind'] == 'application' and
                e['reference'] == ('And.intro' if key == root else None), 'head')
        require([(p['status'], p['role'], p['index']) for p in e['inputs']] ==
                [('present', 'head' if i is None else 'argument', i) for i in indices],
                'ordered ports')
        ports[key] = [p['producer'] for p in e['inputs']]
    require(ports[x] == ports[z] == [bs[4]['id'], bs[3]['id']]
            and ports[y][0] == bs[5]['id'] and set(ports[y][1:]) == {x, z}
            and ports[root] in ([y, y], [y, x]), 'wiring')

    def unfold(k):
        if k not in events:
            return g['interface'].index(k)
        e = events[k]
        return [e['reference'], [[p['role'], p['index'], unfold(p['producer'])]
                                 for p in e['inputs']]]

    report = inspect_cut(g, y, [x, z])
    order = [p['consumer'] for p in report['incoming'] if p['consumer'] in (x, z)]
    require(len(order) == 4, 'incoming')
    row = dict(uses=[int(k == z) for k in ports[y][1:]], firstIncoming=int(order[0] == z),
               cut=report['decision'], retained=len(report['retained']),
               escaping=len(report['escaping']), assertion=g['assertionGraph'])
    return row, report, unfold(root)


def capture(ld, folder):
    require(digest(ld / 'scripts/proof_boundary.py') == BOUNDARY, 'inspector version')
    sys.path.insert(0, str(ld))
    from scripts.proof_boundary import inspect_cut
    cases, hashes = {}, {}
    reports, shapes, sorted_reports = [], [], []
    by_order = defaultdict(list)

    def number(values, value):
        if value not in values:
            values.append(value)
        return values.index(value)

    for i, names in enumerate(BATCHES):
        raw, ports = [folder / f'{s}{i}.json' for s in ('raw', 'ports')]
        hashes.update({p.name: digest(p) for p in (raw, ports)})
        data, graphs = json.loads(raw.read_bytes()), json.loads(ports.read_bytes())
        require(tuple(c['label'] for c in data['cases']) == names
                and set(names) == set(graphs), 'batch')
        for case in data['cases']:
            name = case['label']
            row, report, shape = compact(case['context'], graphs[name], inspect_cut)
            # Compare the entire dictionaries including list order before the ablation.
            row['report'] = number(reports, report)
            row['shape'] = number(shapes, shape)
            reordered = sorted(report['incoming'], key=lambda p: (p['consumer'], p['position']))
            row['sortedReport'] = number(sorted_reports, dict(report, incoming=reordered))
            cases[name] = row
            if name != 'escape':
                # Post hoc. Hold the event iteration order fixed across graphs.
                g = graphs[name]
                bs = case['context']['bindings']
                x, z, y = [b['definition'] for b in bs[6:]]
                events = {e['id']: e for e in g['events']}
                ids = [x, z, y, g['root']]
                for order in permutations(range(4)):
                    permuted = dict(g, events=[events[ids[j]] for j in order])
                    by_order[order].append(inspect_cut(permuted, y, [x, z]))
    require(len(by_order) == 24 and all(len(rs) == 6 and all(r == rs[0] for r in rs)
                                        for rs in by_order.values()), 'order diagnostic')
    return dict(cases=cases, sha256=hashes)


def score(cases):
    names = sum(BATCHES, ())
    require(set(cases) == set(names), 'panel coverage')
    control = cases['escape']
    require((control['cut'], control['escaping'], control['retained']) ==
            ('escape', 1, 1), 'escape control')
    main = {n: cases[n] for n in names[:-1]}
    require(all((r['cut'], r['escaping'], r['retained']) == ('closed', 0, 2)
                for r in main.values()), 'closed cuts')
    words = {n: tuple(r['uses']) for n, r in main.items()}
    require(set(words.values()) == set(permutations((0, 0, 1, 1))), 'balanced panel')
    for fixed in (0, 1):
        groups = defaultdict(list)
        for n, w in words.items():
            groups[partition(w, range(fixed))].append(n)
        expected = [[n] for n in main] if fixed else [['oak', 'elm'], ['fir', 'yew'], ['ash', 'pine']]
        require(list(groups.values()) == expected, 'sharing classes')
        for key in (lambda w: direct(w, 2, fixed), lambda w: graph_key(w, fixed)):
            keys = {name: key(w) for name, w in words.items()}
            for group in expected:
                require([n for n in main if keys[n] == keys[group[0]]] == group,
                        'independent comparison')
    counts = {field: len({r[field] for r in main.values()})
              for field in ('report', 'shape', 'sortedReport')}
    require(all(r['firstIncoming'] == r['uses'][0] for r in main.values()),
            'first-use diagnostic')
    require({(r['report'], r['firstIncoming']) for r in main.values()} == {(0, 0), (1, 1)},
            'report grouping')
    return counts


def main(args):
    require(digest(HERE / 'Panel.lean') == PANEL, 'panel pin')
    frozen = json.loads((HERE / 'observations.json').read_bytes())
    if args:
        require(len(args) == 2, 'expected LEANDUET CAPTURE')
        actual = capture(*(Path(arg).resolve() for arg in args))
        require(actual == frozen, 'fresh observations or byte hashes differ')
    counts = score(frozen['cases'])
    print('six balanced cases:', counts, 'free=3 anchored=6')
    print('PRE-6133 refuted: predicted 1 exact report, observed', counts['report'])
    print('words with anchor settings, ordered comparisons:', exhaustive())


if __name__ == '__main__':
    main(sys.argv[1:])
