"""Read frozen data or compare a fresh LeanDuet run against the release."""
from collections import Counter
import json
from pathlib import Path
import sys

from .compare_support import V, compare_panel, edge
from .extract import HERE, PANEL, REVISION, digest


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def name(term):
    require(term[0] == 'const', 'expected constant')
    parts, n = [], term[1]
    while n:
        require(n[1] == 'str', 'unexpected name')
        parts.append(n[2])
        n = n[0]
    return '.'.join(reversed(parts))


def args(t, head, arity):
    items = []
    while t[0] == 'app':
        items.append(t[2])
        t = t[1]
    require(name(t) == head and len(items) == arity, 'expected ' + head)
    return items[::-1]


def read_bound(claim):
    ty, inst, lhs, rhs = args(claim, 'LE.le', 4)
    require((name(ty), name(inst)) == ('Nat', 'instLENat'), 'wrong order')
    n, val, _ = args(rhs, 'OfNat.ofNat', 3)
    require(n == ty and val == ['nat', '2'], 'wrong bound')
    i, j, k, _, x, y = args(lhs, 'HAdd.hAdd', 6)
    require(i == j == k == ty, 'wrong addition')
    def vertex(t):
        require(t[:2] == ['app', ['local', 0]], 'wrong weight')
        s = name(t[2])
        require(s in {'OrbitCover.V.' + v for v in V}, 'wrong vertex')
        return s[-1]
    return edge(vertex(x), vertex(y))


def rows(ctx, g):
    """Follow actual proof producers from the root. No parsing pretty text."""
    require(ctx['source']['sha256'] == PANEL and ctx['coverage']['opaqueTerms'] == 0
            and ctx['proofStatus'].startswith('lean_checked')
            and 'sorryAx' not in ctx['axioms'], 'unchecked term')
    require(g['status'] == 'projected' and g['profile'] == 'proof-ports-v1'
            and len(g['interface']) == 2, 'projection unavailable')
    events = {e['id']: e for e in g['events']}
    claims = {r['id']: r['claim'] for r in ctx['evidence'] if r['id'].startswith('term:')}
    require(len(events) == len(g['events']), 'duplicate event')
    def ports(k, rule, indices):
        e = events[k]
        require(e['reference'] == rule and e['kind'] == 'application', 'unexpected rule')
        ps = e['inputs']
        require(len(ps) == len(indices) and all(p['status'] == 'present' and
                p['role'] == ('head' if p['index'] is None else 'argument') for p in ps),
                'bad role or multiplicity')
        d = {p['index']: p['producer'] for p in ps}
        require(set(d) == set(indices), 'bad port')
        return [d[i] for i in indices]
    *packs, balance = ports(g['root'], 'OrbitCover.finish', [4, 5, 6, 7])
    require(balance in events and len(set(packs)) == 3, 'missing premises')
    out = []
    for p in packs:
        pairs = []
        for k in ports(p, 'OrbitCover.pack', [3, 4, 5]):
            hyp, distinct = ports(k, None, [None, 2])
            require(hyp == g['interface'][1] and distinct in events, 'wrong premise')
            pairs.append(read_bound(claims[k]))
        out.append(pairs)
    return out


def shape(g):
    # Control erasing all object values, including the name of the auxiliary
    # arithmetic proof. Retain application structure and ordered proof uses.
    es = {e['id']: e for e in g['events']}
    def tree(k):
        if k in g['interface']:
            return ('binding', g['interface'].index(k))
        e = es[k]
        return (e['kind'], tuple((p['role'], p['index'], tree(p['producer']))
                                 for p in e['inputs']))
    return tree(g['root'])


def collect(folder):
    paths = [folder / n for n in ('raw0.json', 'ports0.json')]
    raw, graphs = (json.loads(p.read_bytes()) for p in paths)
    require(len(raw['cases']) == 4 and len(raw['statementComparisons']) == 6
            and all(c['statementDefEq'] for c in raw['statementComparisons']), 'types')
    cases, status = {}, {}
    for case in raw['cases']:
        n, ctx = case['label'], case['context']
        require(ctx['declaration'] == 'OrbitCover.' + n and n not in cases, 'identity')
        g = graphs[n]
        cases[n] = rows(ctx, g)
        status[n] = dict(assertionGraph=g['assertionGraph'], events=len(g['events']),
                         axioms=ctx['axioms'])
    return dict(revision=REVISION, panel=PANEL, cases=cases, status=status,
                argumentRecovery=raw['argumentRecovery'],
                statementEquivalence=raw['statementEquivalence'],
                shapes=len({shape(g) for g in graphs.values()}),
                sha256={p.name: digest(p) for p in paths})


def score(frozen):
    cases = frozen['cases']
    solutions, results = compare_panel(cases)
    # Look at the registered predictions only after computing the comparisons.
    expected = dict(alder=['ab cd ef', 'ac be df', 'af bd ce'],
                    birch=['ab cd ef', 'ac be df', 'ad bf ce'],
                    maple=['ef ab cd', 'ce ad bf', 'be df ac'],
                    willow=['ef ab cd', 'ce af bd', 'be df ac'])
    require(cases == {k: [s.split() for s in v] for k, v in expected.items()},
            'unexpected premises')
    counts = {n: len(ss) for n, ss in solutions.items()}
    require(counts == dict(alder=3, willow=3, birch=1, maple=1), 'tight solutions')
    for (a, b), (local, iso, same) in results.items():
        require(len(local) == 9 and all(local), 'missing local map')
        require(same == (iso > 0) == (counts[a] == counts[b]), 'global disagreement')
        print(a, b, 'local maps per patch', sorted(set(local)), 'global maps', iso,
              'PARALLAX', 'identified' if same else 'separated')
    print('Tight counts', counts, 'erased shapes', frozen['shapes'])
    print('Native', frozen['argumentRecovery'],
          Counter(v['assertionGraph'] for v in frozen['status'].values()))


if __name__ == '__main__':
    data = json.loads((HERE / 'observations.json').read_bytes())
    require(data['panel'] == digest(HERE / 'Bounds.lean') == PANEL
            and data['revision'] == REVISION, 'pins')
    if len(sys.argv) == 2:
        require(collect(Path(sys.argv[1])) == data, 'changed capture')
    elif len(sys.argv) != 1:
        raise SystemExit('Pass at most one evidence folder')
    score(data)
