"""Recover the ordered circuit from proof inputs, then forget proof identity."""
import json
from pathlib import Path
import sys

from ..semantic.replay import args, name, require, shape
from .charts import compare
from .extract import BATCH, EXTRA, HERE, MORE, PANEL, REVISION, digest


def read_link(claim):
    m, = args(claim, 'OrbitLoop.Reversible', 1)
    entries = []
    for item in args(m, 'OrbitLoop.M.mk', 4):
        ty, literal, instance = args(item, 'OfNat.ofNat', 3)
        require(name(ty) == 'OrbitLoop.R' and literal in [['nat', str(i)] for i in range(4)],
                'expected residue')
        modulus, _, value = args(instance, 'Fin.instOfNat', 3)
        nat, four, _ = args(modulus, 'OfNat.ofNat', 3)
        require(value == literal and name(nat) == 'Nat' and four == ['nat', '4'], 'modulus')
        entries.append(int(literal[1]))
    return entries


def edges(ctx, g, pin):
    require(ctx['source']['sha256'] == pin and ctx['coverage']['opaqueTerms'] == 0
            and ctx['proofStatus'].startswith('lean_checked') and 'sorryAx' not in ctx['axioms'],
            'unchecked term')
    require(g['status'] == 'projected' and g['profile'] == 'proof-ports-v1'
            and not g['interface'], 'projection')
    es = {e['id']: e for e in g['events']}
    require(len(es) == len(g['events']), 'duplicate event')
    root = es[g['root']]
    require(root['reference'] == 'OrbitLoop.close', 'root')
    ports = root['inputs']
    require(len(ports) == 4 and {p['index'] for p in ports} == {3, 4, 5, 7} and
            all(p['status'] == 'present' and p['role'] == 'argument' for p in ports), 'ports')
    out = []
    # The fourth input carries the enumeration proof. Never read it for scoring.
    for i in (3, 4, 5):
        k, = [p['producer'] for p in ports if p['index'] == i]
        require(es[k]['reference'] == 'OrbitLoop.link', 'producer')
        claim, = [e['claim'] for e in ctx['evidence'] if e['id'] == k]
        out.append(read_link(claim))
    return out


def capture(folder, extra=False):
    pin, batch = (EXTRA, MORE) if extra else (PANEL, BATCH)
    files = [folder / s for s in ('raw.json', 'ports.json')]
    raw, graphs = (json.loads(p.read_bytes()) for p in files)
    require([c['label'] for c in raw['cases']] == list(batch) and set(graphs) == set(batch)
            and len(raw['statementComparisons']) == (1 if extra else 6)
            and all(c['statementDefEq'] for c in raw['statementComparisons']), 'panel')
    cases, status = {}, {}
    for case in raw['cases']:
        n, ctx = case['label'], case['context']
        require(ctx['declaration'] == 'OrbitLoop.' + n, 'identity')
        g = graphs[n]
        cases[n] = edges(ctx, g, pin)
        status[n] = dict(assertionGraph=g['assertionGraph'], events=len(g['events']),
                         axioms=ctx['axioms'])
    return dict(revision=REVISION, panel=pin, cases=cases, status=status,
                argumentRecovery=raw['argumentRecovery'],
                statementEquivalence=raw['statementEquivalence'],
                shapes=len({shape(g) for g in graphs.values()}),
                sha256={p.name: digest(p) for p in files})


def score(data):
    require(data['panel'] == digest(HERE / 'Panel.lean') == PANEL
            and data['revision'] == REVISION, 'pins')
    tabs, rows = compare(data['cases'])
    d, s, n = [0, 3, 3, 0], [0, 1, 1, 0], [3, 0, 0, 3]
    require(data['cases'] == dict(larch=[d,d,s], aspen=[d,d,n], hazel=[s,d,d], cedar=[n,d,d]),
            'edge mismatch')
    require(all(len(tab) == 4 for tab in tabs.values()), 'solution count')
    for pair, r in rows.items():
        same = pair in [('aspen', 'cedar'), ('hazel', 'larch')]
        require(all(r['local']) and r['set_charts'] and r['set_key'], 'local or set failure')
        require(same == r['parallax'] == (r['additive_charts'] > 0) == (r['table_maps'] > 0),
                'global mismatch')
    return tabs, rows


def supplemental(data):
    require(data['panel'] == digest(HERE / 'Extra.lean') == EXTRA
            and data['revision'] == REVISION, 'extra pins')
    tabs, rows = compare(data['cases'])
    require(data['cases'] == dict(juniper=[[3, 0, 0, 3]]*3, elm=[[1, 2, 2, 1]]*3),
            'extra edge mismatch')
    return tabs, rows


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('Pass at most one evidence folder')
    for extra, filename, run in [(False, 'observations.json', score),
                                 (True, 'supplement.json', supplemental)]:
        data = json.loads((HERE / filename).read_bytes())
        if len(sys.argv) == 2:
            folder = Path(sys.argv[1])
            fresh = capture(folder / 'extra' if extra else folder, extra)
            require(fresh == data, 'changed evidence')
        tabs, rows = run(data)
        print(filename, data['argumentRecovery'], data['status'], 'erased shapes', data['shapes'])
        for n, tab in tabs.items():
            print(n, len(tab), 'solutions', tab)
        for pair, row in rows.items():
            print(pair, row)
