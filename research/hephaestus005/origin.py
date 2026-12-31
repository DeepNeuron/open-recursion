"""Search disjoint layers and exhaustively inject single physical events."""
from collections import Counter, deque
from itertools import combinations, product
import json

from research.hephaestus002.synth import A, B, PRICE, bit

GROUPS = range(3)
BLANKS = (8, 9)
COST = PRICE + (2, 2)


def moves(waiting, live):
    """A new control needs a donor position in each other group."""
    caps = [min([waiting] + [live[j] for j in GROUPS if j != i]) for i in GROUPS]
    for grow in product(*(range(n+1) for n in caps)):
        n = sum(grow)
        if n > waiting:
            continue
        free = [live[i] - (n - grow[i]) for i in GROUPS]
        if min(free) < 0:
            continue
        for fold in product(*(range(k//2 + 1) for k in free)):
            if n or sum(fold):
                after = tuple(live[i] + grow[i] - fold[i] for i in GROUPS)
                yield grow + fold, (waiting-n, after)


def search():
    """FIFO traversal, with lexicographically ordered edges of unit length."""
    start = (7, (1, 1, 0))
    queue = deque([(start, ())])
    seen = {start}
    while queue:
        state, path = queue.popleft()
        if state == (0, (1, 1, 1)):
            return path
        for action, nxt in moves(*state):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, path + (action,)))
    raise ValueError("no schedule")


def materialize(path):
    pools = [[8], [9], []]
    fresh = iter(range(1, 8))
    layers = []
    for action in path:
        # Use expensive wires first. Preserve a cheapest root in each group.
        free = [sorted(pool, key=lambda x: (COST[x-1], x)) for pool in pools]
        layer = []
        for i, n in enumerate(action[:3]):
            for _ in range(n):
                c = next(fresh)
                layer.append((c, *(free[j].pop() for j in GROUPS if j != i)))
                pools[i].append(c)
        for i, n in enumerate(action[3:]):
            for _ in range(n):
                c, t = free[i].pop(), free[i].pop()
                layer.append((c, t))
                pools[i].remove(c)
        layers.append(layer)
    assert list(map(len, pools)) == [1, 1, 1]
    return layers, tuple(p[0] for p in pools)


def pulses(route):
    return [(g[0], t) for g in route for t in g[1:]]


def events(route, roots, width):
    for i in BLANKS:
        yield -1, bit(i)
    for k, g in enumerate(route):
        for n in range(1, min(width, len(g))+1):
            for subset in combinations(g, n):
                yield k, sum(map(bit, subset))
    for i in roots:
        yield len(route), bit(i)


def measure(y, route, roots, fault=None):
    at, error = fault if fault is not None else (-2, 0)
    if at == -1:
        y ^= error
    for k, g in enumerate(route):
        if y & bit(g[0]):
            for t in g[1:]:
                y ^= bit(t)
        if k == at:
            y ^= error
    if at == len(route):
        y ^= error
    return tuple(int(bool(y & bit(t))) for t in roots)


def audit(route, roots, width):
    counts = Counter(clean=0, alarm=0, unchanged=0, wrong=0)
    faults = list(events(route, roots, width))
    for parity, shots in [(1, A), (0, B)]:
        for x in shots:
            clean = measure(x, route, roots)
            assert clean == (parity,)*3
            counts['clean'] += 1
            for fault in faults:
                bits = measure(x, route, roots, fault)
                if bits == clean:
                    counts['unchanged'] += 1
                elif len(set(bits)) > 1:
                    counts['alarm'] += 1
                else:
                    counts['wrong'] += 1
    return dict(counts)


def report():
    path = search()
    layers, roots = materialize(path)
    route = sum(layers, [])
    cost = len(BLANKS) + sum(len(g)-1 for g in route) + sum(COST[i-1] for i in roots)
    return dict(cost=cost, depth=len(path), actions=path, layers=layers, reads=roots,
                atomic=audit(route, roots, 2), split=audit(pulses(route), roots, 2),
                unrestricted=audit(route, roots, 3))


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
