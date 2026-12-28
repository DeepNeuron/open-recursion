"""Read-only contraction certificates for small, trusted proof-ports-v1 DAGs.

Output origins are distinct event IDs. Repeated outward occurrences may
refer to the same slot. The original projection remains authoritative.
"""
from graphlib import CycleError, TopologicalSorter
from itertools import combinations


def require(ok, message):
    if not ok:
        raise ValueError(message)


def reentry(edges, region):
    """Reachability through exterior events only, independent of the quotient."""
    after = {v for u, v in edges if u in region and v not in region}
    while True:
        more = {v for u, v in edges if u in after}
        if more & region:
            return True
        if more <= after:
            return False
        after.update(more)


def cyclic(edges, region):
    block = object()
    graph = TopologicalSorter()
    for u, v in edges:
        if u in region and v in region:
            continue
        graph.add(block if v in region else v, block if u in region else u)
    try:
        graph.prepare()
        return False
    except CycleError:
        return True


def census():
    checked = blocked = 0
    for n in range(1, 6):
        possible = list(combinations(range(n), 2))
        for mask in range(1 << len(possible)):
            edges = [e for i, e in enumerate(possible) if mask & (1 << i)]
            for bits in range(1, 1 << n):
                region = {i for i in range(n) if bits & (1 << i)}
                bad = reentry(edges, region)
                require(bad == cyclic(edges, region), (edges, region))
                blocked += bad
                checked += 1
    return checked, blocked


def read(g):
    require(g['status'] == 'projected' and g['profile'] == 'proof-ports-v1', 'unresolved')
    events = {e['id']: e for e in g['events']}
    free = set(g['interface'])
    require(len(events) == len(g['events']) and g['root'] in events and
            not free.intersection(events) and len(free) == len(g['interface']), 'identity')
    ports = []
    for consumer, e in events.items():
        for i, p in enumerate(e['inputs']):
            require(p.get('status') == 'present' and
                    (p['producer'] in events or p['producer'] in free), 'unresolved')
            ports.append(dict(p, consumer=consumer, position=i))
    edges = [(p['producer'], p['consumer']) for p in ports]
    require(not cyclic(edges, set()), 'source is cyclic')
    return events, sorted(ports, key=lambda p: (p['consumer'], p['position'])), edges


def signature(g, outputs, fixed=()):
    """Ordered output roots share one event dictionary, including hidden uses."""
    events, _, _ = read(g)
    free = {k: i for i, k in enumerate(g['interface'])}
    classes = {}

    def visit(k):
        if k in free:
            return ('slot', free[k])
        if k in fixed:
            return ('anchor', k)
        if k in classes:
            return ('reuse', classes[k])
        number = classes[k] = len(classes)
        e = events[k]
        return ('define', number, e['kind'], e['reference'], e['type'],
                tuple((p['role'], p['index'], visit(p['producer'])) for p in e['inputs']))

    return tuple(visit(k) for k in outputs)


def contract(g, region, outputs):
    """Build a candidate with a physical input list and virtual output origins.

    Root stays outside. There must be one port per distinct exported source.
    Interior uses are traceable through the evidence DAG. No term is changed.
    """
    events, ports, edges = read(g)
    require(region <= events.keys() and g['root'] not in region, 'invalid region')
    require(outputs and len(set(outputs)) == len(outputs) and set(outputs) <= region,
            'output identities')
    incoming = [p for p in ports if p['consumer'] in region and p['producer'] not in region]
    outgoing = [p for p in ports if p['consumer'] not in region and p['producer'] in region]
    require({p['producer'] for p in outgoing} <= set(outputs), 'unexported producer')
    reached = set(outputs)
    while True:
        more = {u for u, v in edges if v in reached and u in region}
        if more <= reached:
            break
        reached.update(more)
    require(reached == region, 'unobserved interior')
    require(not reentry(edges, region), 'exterior return')
    routes = tuple(outputs.index(p['producer']) for p in outgoing)
    return dict(inputs=incoming, consumers=outgoing, origins=tuple(outputs),
                routes=routes, trace=signature(g, outputs, events.keys() - region))


def verify(g, region, outputs, candidate):
    """Check a proposed view against a fixed ordered interface and trusted source."""
    try:
        expected = contract(g, region, outputs)
    except (KeyError, TypeError):
        return 'unresolved'
    except ValueError as exc:
        return 'unresolved' if str(exc) == 'unresolved' else 'reject'
    if not isinstance(candidate, dict) or not expected.keys() <= candidate.keys():
        return 'unresolved'
    return 'preserved' if candidate == expected else 'reject'


def batch(g, edits):
    """Check disjoint atomic edits against one snapshot, then the joint quotient.

    Shared connections between blocks retain their original event IDs.
    A schedule is only a dependency order. No proof terms are rewritten.
    """
    events, _, edges = read(g)
    owners, views = {}, []
    for region, outputs in edits:
        require(not region.intersection(owners), 'overlapping regions')
        slot = ('block', len(views))
        views.append(contract(g, region, outputs))
        owners.update(dict.fromkeys(region, slot))
    quotient = TopologicalSorter()
    for k in events:
        quotient.add(owners.get(k, k))
    for u, v in edges:
        a, b = owners.get(u, u), owners.get(v, v)
        if a != b:
            quotient.add(b, a)
    try:
        return views, tuple(quotient.static_order())
    except CycleError as exc:
        raise ValueError('joint cycle') from exc
