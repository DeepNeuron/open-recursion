"""Orbit 129. Run as a module from the repository root."""
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

from ..comparison.compare import Family, Graph, Node, compare
from .extract import BATCHES, HERE, PANEL, REVISION, digest

NAMES = ('elm', 'ash', 'pine', 'fir', 'yew', 'oak', 'lime', 'cedar')
KEYS = ('x0', 'x1', 'y0', 'y1', 'z0', 'z1', 'end')
SLOTS = ('P', 'P → X', 'X → Y', 'X → Y → Z')
LAYERS = ('X', 'X', 'Y', 'Y', 'Z', 'Z', 'Z ∧ Z')
ROLES = {'X': ('head', '0'), 'Y': ('head', '0'),
         'Z': ('head', '0', '1'), 'Z ∧ Z': ('2', '3')}


def require(test, msg):
    if not test:
        raise ValueError(msg)


def compact(ctx, g):
    """Resolve each producer via the native let binding table, never traversal order."""
    require(ctx['source']['sha256'] == PANEL and ctx['proofStatus'] == 'lean_checked_no_axioms'
            and not ctx['axioms'] and ctx['coverage']['opaqueTerms'] == 0, 'proof audit')
    require(g['status'] == 'projected' and g['profile'] == 'proof-ports-v1', 'missing projection')
    bindings = ctx['bindings']
    require([b['slot'] for b in bindings] == list(range(14))
            and [b['id'] for b in bindings[:8]] == g['interface']
            and tuple(b['display'] for b in bindings[4:8]) == SLOTS, 'interface')
    events = {e['id']: e for e in g['events']}
    ids = [b['definition'] for b in bindings[8:]] + [g['root']]
    require(len(events) == len(g['events']) == len(set(ids)) == 7
            and set(ids) == set(events), 'lost or extra occurrence')
    keys = dict(zip(ids, KEYS))
    keys.update({b['id']: str(b['slot']) for b in bindings[4:8]})
    rows = {}
    for eid, layer in zip(ids, LAYERS):
        e = events[eid]
        require(e['type'] == layer and e['kind'] == 'application'
                and e['reference'] == ('And.intro' if eid == g['root'] else None), 'rule')
        inputs = {}
        for p in e['inputs']:
            require(p['status'] == 'present' and
                    ((p['role'] == 'head' and p['index'] is None) or
                     (p['role'] == 'argument' and type(p['index']) is int)), 'unknown input')
            role = 'head' if p['index'] is None else str(p['index'])
            require(role not in inputs, 'repeated port')
            inputs[role] = keys[p['producer']]
        require(set(inputs) == set(ROLES[layer]), 'port mismatch')
        rows[keys[eid]] = [inputs[r] for r in ROLES[layer]]
    return rows


def interface(t):
    """Erase Pi display names only. Keep binder info and de Bruijn indices."""
    if t[0] == 'pi':
        return 'pi', t[2], interface(t[3]), interface(t[4])
    if t[0] == 'app':
        return 'app', interface(t[1]), interface(t[2])
    require(t[0] in ('sort', 'const', 'bound'), 'unexpected statement node')
    return t


def capture(folder, batches=BATCHES):
    cases, hashes = {}, {}
    statement = None
    for i, batch in enumerate(batches):
        raw, ports = [folder / f'{s}{i}.json' for s in ('raw', 'ports')]
        hashes.update({p.name: digest(p) for p in (raw, ports)})
        data, graphs = json.loads(raw.read_bytes()), json.loads(ports.read_bytes())
        require(tuple(c['label'] for c in data['cases']) == batch
                and set(graphs) == set(batch), 'wrong cases')
        require(data['statementEquivalence'] == 'definitionally_equal' and
                len(data['statementComparisons']) == 6 and
                all(p['statementDefEq'] for p in data['statementComparisons']), 'statements')
        for c in data['cases']:
            name, ctx = c['label'], c['context']
            require(name not in cases and ctx['declaration'] == 'OrbitGluing.' + name, 'selector')
            if statement is None:
                statement = interface(ctx['statement'])
            require(statement == interface(ctx['statement']), 'cross-batch interface')
            cases[name] = dict(inputs=compact(ctx, graphs[name]),
                               argumentRecovery=data['argumentRecovery'],
                               assertionGraph=graphs[name]['assertionGraph'])
    require(set(cases) == set(NAMES), 'incomplete panel')
    return dict(revision=REVISION, panel=PANEL, sha256=hashes, cases=cases)


def graph(rows):
    require(set(rows) == set(KEYS), 'event set')
    nodes = [Node(str(i), ty, 'hyp', slot=str(i)) for i, ty in enumerate(SLOTS, 4)]
    for k, ty in zip(KEYS, LAYERS):
        ports = tuple(zip(ROLES[ty], rows[k], strict=True))
        nodes.append(Node(k, ty, 'And.intro' if k == 'end' else 'apply', ports))
    return Graph('end', tuple(nodes))


def wiring(rows):
    """Return the three permutations indexed by consumer. All other roles fixed."""
    require(rows['end'] == ['z0', 'z1'], 'ordered root')
    for i in '01':
        require(rows['x'+i] == ['5', '4'] and rows['y'+i][0] == '6'
                and rows['z'+i][0] == '7', 'fixed boundary')
    def edge(producer, consumer, arg):
        keys = [rows[consumer+i][arg] for i in '01']
        require(sorted(keys) == [producer+'0', producer+'1'], 'not a perfect matching')
        return tuple(int(k[1]) for k in keys)
    return edge('x', 'y', 1), edge('y', 'z', 2), edge('x', 'z', 1)


def sections(a, b):
    """Each patch lists (layer flip, first wire flip, second wire flip).
    Name each wire by the index at its source. No parity test here.
    """
    def matches(edge, consumer, wire):
        return all(a[edge][i] ^ wire == b[edge][i ^ consumer] for i in (0, 1))
    options = list(product(range(2), repeat=3))
    xs = [(x, u, w) for x, u, w in options if u == x == w]
    ys = [(y, u, v) for y, u, v in options if matches(0, y, u) and v == y]
    zs = [(z, v, w) for z, v, w in options if z == 0 and matches(1, z, v) and matches(2, z, w)]
    joint = [(x, y, z) for (x, u, w), (y, p, v), (z, q, r) in product(xs, ys, zs)
             if u == p and v == q and w == r]
    return (xs, ys, zs), joint


def unfold(g):
    nodes = {v.key: v for v in g.nodes}
    def visit(k):
        n = nodes[k]
        return n.claim, n.rule, n.slot, tuple((role, visit(p)) for role, p in n.inputs)
    return visit(g.root)


def analyze(cases):
    require(set(cases) == set(NAMES), 'panel')
    graphs = {k: graph(c['inputs']) for k, c in cases.items()}
    wires = {k: wiring(c['inputs']) for k, c in cases.items()}
    for i, k in enumerate(NAMES):
        require(tuple(edge[0] for edge in wires[k]) ==
                (i >> 2, (i >> 1) & 1, i & 1), 'source wiring differs from Lean audit')
    tally = Counter()
    for i, j in product(range(8), repeat=2):
        a, b = NAMES[i], NAMES[j]
        local, joint = sections(wires[a], wires[b])
        for layer, choices in zip('XYZ', local):
            tally[layer] += bool(choices)
        left, right = graphs[a], graphs[b]
        decision = compare(Family((left,), True), Family((right,), True))
        expected = (i ^ j).bit_count() % 2 == 0
        require(len(joint) == int(expected) and
                decision == ('identified' if expected else 'separated'), f'{a} / {b}')
        tally[decision] += 1
        tally['unfolded_equal'] += unfold(left) == unfold(right)
    require(all(tally[k] == 64 for k in 'XYZ'), 'missing local match')
    return dict(tally)


def main():
    frozen = json.loads((HERE / 'observations.json').read_bytes())
    require(frozen['panel'] == digest(HERE / 'Panel.lean') == PANEL
            and frozen['revision'] == REVISION, 'wrong pin')
    if len(sys.argv) == 2:
        require(capture(Path(sys.argv[1])) == frozen, 'capture differs')
    elif len(sys.argv) != 1:
        raise SystemExit('Expected zero or one capture directory')
    cases = frozen['cases']
    print(Counter((r['argumentRecovery'], r['assertionGraph']) for r in cases.values()))
    print(analyze(cases))


if __name__ == '__main__':
    main()
