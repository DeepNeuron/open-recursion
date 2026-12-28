"""Run from the repository root. See README for fresh and frozen modes."""
from itertools import permutations
import json
from pathlib import Path
import sys

from ..comparison.compare import Graph, Node, canonical
from .cut import census, contract, read, require, signature, verify
from .extract import BATCHES, HERE, PANEL, digest

ROUND2 = {
    'ports0.json': ('9c72d2bba92de750f395272e406ca3e34e4fc6a695c6a86e640bedb2a88e2bb0',
                    ('shared', 'separate')),
    'ports1.json': ('084e0f17fcb237e84ecc3369fdc8c482f853af118faeee5ba6c578824ef02c3d',
                    ('repeated',)),
    'ports3.json': ('5388be4b0129374dd97f99bd0a3a7c2a1e3cc57a4f5ceaa13098a1d4490717e3',
                    ('double',)),
}


def parallax(g):
    nodes = [Node(str(k), 'input', 'hyp', slot=str(i)) for i, k in enumerate(g['interface'])]
    for e in g['events']:
        ports = tuple((f"{p['role']}.{p['index']}", str(p['producer'])) for p in e['inputs'])
        nodes.append(Node(str(e['id']), e['type'], e['reference'] or e['kind'], ports))
    return canonical(Graph(str(g['root']), tuple(nodes)))[0]


def roots(g):
    events, _, _ = read(g)
    root = events[g['root']]
    require(root['reference'] == 'And.intro' and
            [(p['role'], p['index']) for p in root['inputs']] ==
            [('argument', 2), ('argument', 3)], 'root')
    return [p['producer'] for p in root['inputs']]


def panel(g):
    events, _, _ = read(g)
    region = events.keys() - {g['root']}
    uses = roots(g)
    outputs = list(dict.fromkeys(uses))
    view = contract(g, region, outputs)
    require(verify(g, region, outputs, view) == 'preserved', 'round trip')
    rows = []
    for out in uses:
        ps = events[out]['inputs']
        require([(p['role'], p['index']) for p in ps] ==
                [('head', None), ('argument', 0), ('argument', 1), ('argument', 2)]
                and ps[0]['producer'] == g['interface'][5], 'apply3')
        row = tuple(p['producer'] for p in ps[1:])
        require(len(set(row)) == 3 and all(events[x]['reference'] == 'id' for x in row),
                'wrapper sources')
        rows.append(row)
    require(set(rows[0]) == set(rows[1]), 'overlap')
    # Independent oracle. Try all six relabellings, with output aliasing fixed.
    oracle = (uses[0] == uses[1], min(tuple(order.index(x) for x in rows[0] + rows[1])
                                      for order in permutations(rows[0])))
    return dict(boundary=(view['inputs'], view['consumers']),
                local=tuple(signature(g, [u]) for u in uses),
                joint=signature(g, uses), oracle=oracle, graph=parallax(g),
                match=tuple(rows[0].index(x) for x in rows[1]))


def wrapper(g):
    events, _, _ = read(g)
    region = {k for k, e in events.items() if e['reference'] != 'And.intro'}
    endpoint, = [k for k in region if events[k]['reference'] == 'Eq.mpr']
    internal, = [p['producer'] for p in events[endpoint]['inputs'] if p['index'] == 2]
    external = [p['producer'] for e in events.values() if e['reference'] == 'And.intro'
                for p in e['inputs'] if p['producer'] in region and p['producer'] != endpoint]
    exported, = set(external)
    require(events[internal]['reference'] == events[exported]['reference'] == 'id', 'wrapper')
    outputs = [endpoint, exported]
    view = contract(g, region, outputs)
    require(verify(g, region, outputs, view) == 'preserved', 'round trip')
    require(verify(g, region, [endpoint], view) == 'reject', 'missing output')
    require(verify(g, region, outputs, dict(view, routes=view['routes'][:-1])) == 'reject',
            'dropped occurrence')
    return dict(shared=internal == exported, wrapperUses=len(external),
                local=tuple(signature(g, [u]) for u in outputs), joint=view['trace'])


def capture(folder, packet):
    graphs, hashes = {}, {}
    for i, names in enumerate(BATCHES):
        raw, ports = [folder / f'{s}{i}.json' for s in ('raw', 'ports')]
        hashes.update({p.name: digest(p) for p in (raw, ports)})
        cases, batch = json.loads(raw.read_bytes())['cases'], json.loads(ports.read_bytes())
        require(tuple(c['label'] for c in cases) == names and set(batch) == set(names), 'batch')
        for case in cases:
            ctx = case['context']
            require(ctx['source']['sha256'] == PANEL and not ctx['axioms']
                    and ctx['proofStatus'] == 'lean_checked_no_axioms', 'panel audit')
        graphs.update(batch)
    for name, (pin, labels) in ROUND2.items():
        require(digest(packet / name) == pin, 'Round 2 projection')
        data = json.loads((packet / name).read_bytes())
        graphs.update({n: data[n] for n in labels})
    # Full native equality, before shortening any occurrence paths.
    names = BATCHES[0] + BATCHES[1]
    boundaries = [panel(graphs[n])['boundary'] for n in names]
    require(all(x == boundaries[0] for x in boundaries), 'native crossing records')
    return dict(sha256=hashes, cases={n: pack(g) for n, g in graphs.items()})


def pack(g):
    """Freeze the proof incidence slice only. Use one sorted path dictionary per case."""
    events, ports, _ = read(g)
    keys = sorted(set(g['interface']) | set(events) | {p['evidence'] for p in ports})
    code = {k: i for i, k in enumerate(keys)}
    require(g['assertionGraph'] == 'unresolved', 'assertion status')
    require(all(e['kind'] == 'application' for e in events.values()), 'event kind')
    require(all(set(p) == {'consumer', 'position', 'status', 'evidence', 'role', 'index',
                           'producer'} for p in ports), 'unpacked field')
    return dict(root=code[g['root']], interface=[code[x] for x in g['interface']],
                events=[[code[k], e['type'], e['reference'],
                         [[p['role'], p['index'], code[p['producer']], code[p['evidence']]]
                          for p in e['inputs']]] for k, e in sorted(events.items())])


def unpack(data):
    return dict(root=data['root'], interface=data['interface'], status='projected',
                profile='proof-ports-v1',
                events=[dict(id=k, type=t, reference=r, kind='application',
                             inputs=[dict(role=role, index=i, producer=u, evidence=w,
                                          status='present') for role, i, u, w in ps])
                        for k, t, r, ps in data['events']])


def score(data):
    graphs = {n: unpack(g) for n, g in data['cases'].items()}
    names = BATCHES[0] + BATCHES[1]
    rows = {n: panel(graphs[n]) for n in (*names, 'birch', 'twice')}
    for n in names:
        require(rows[n]['boundary'] == rows['oak']['boundary'] and
                rows[n]['local'] == rows['oak']['local'], 'boundary or local')
    require([rows[n]['match'] for n in names] == list(permutations(range(3))), 'matching')
    require(rows['twice']['local'] == rows['oak']['local'], 'alias control')
    for a, x in rows.items():
        for b, y in rows.items():
            expected = a == b or {a, b} == {'birch', 'fir'}
            for key in ('joint', 'oracle', 'graph'):
                require((x[key] == y[key]) == expected, (a, b, key))
    controls = {n: wrapper(graphs[n]) for n in ('shared', 'separate', 'repeated', 'double')}
    require([(r['shared'], r['wrapperUses']) for r in controls.values()] ==
            [(True, 1), (False, 1), (True, 2), (True, 2)], 'Round 2 controls')
    require(controls['shared']['local'] == controls['separate']['local'] and
            controls['shared']['joint'] != controls['separate']['joint'], 'copy')
    g = graphs['chain']
    outputs = roots(g)
    region = read(g)[0].keys() - {g['root']}
    require(verify(g, set(outputs), outputs, {}) == 'reject', 're-entry')
    contract(g, region, outputs)
    return len(rows)**2, len(controls)


def main(args):
    require(digest(HERE / 'Panel.lean') == PANEL, 'panel pin')
    frozen = json.loads((HERE / 'observations.json').read_bytes())
    if args:
        require(len(args) == 2, 'expected capture and Round 2 packet directories')
        require(capture(*(Path(a) for a in args)) == frozen, 'fresh capture differs')
    print('ordered comparisons per method, Round 2 cases:', score(frozen))
    print('DAG/region pairs, atomic cycles:', census())


if __name__ == '__main__':
    main(sys.argv[1:])
