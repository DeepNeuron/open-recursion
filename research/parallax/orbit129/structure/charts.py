"""Exact comparisons on a directed triangle with marked vertices."""
from itertools import combinations, combinations_with_replacement, permutations, product

from ..comparison.compare import Graph, Node, canonical

F = tuple(product(range(4), repeat=2))
IDX = {p: i for i, p in enumerate(F)}
I = tuple(range(16))


def matrix(m):
    if len(m) != 4 or any(type(x) is not int or x not in range(4) for x in m):
        raise ValueError('expected four residues')
    a, b, c, d = m
    return tuple(IDX[(a*x+b*y) % 4, (c*x+d*y) % 4] for x, y in F)


def compose(g, f):
    return tuple(g[i] for i in f)


# An additive map is determined by the two basis images, hence a 2x2 matrix.
GL = tuple(m for m in map(matrix, product(range(4), repeat=4)) if len(set(m)) == 16)


def triangle(ms):
    edges = tuple(map(matrix, ms))
    if len(edges) != 3 or any(compose(p, p) != I for p in edges):
        raise ValueError('expected three involutions')
    return edges


def transport(left, right, start=0, close=True):
    """Root the path at start. The previous chart forces the next chart."""
    n = 0
    for root in GL:
        f = root
        for j in (start, (start+1) % 3, (start+2) % 3):
            # left[j] is its own inverse
            f = compose(right[j], compose(f, left[j]))
            if f not in GL:
                raise ValueError('lost additivity')
            if not close and j == (start+1) % 3:
                break
        n += not close or f == root
    return n


def holonomy(t):
    return compose(t[2], compose(t[1], t[0]))


def cycles(h):
    if sorted(h) != list(I):
        raise ValueError('not a permutation')
    todo = set(I)
    out = []
    while todo:
        p = min(todo)
        cycle = []
        while p in todo:
            cycle.append(p)
            todo.remove(p)
            p = h[p]
        out.append(tuple(cycle))
    return sorted(out, key=lambda c: (len(c), c))


def set_charts(left, right):
    """Match equal cycles and check the three commuting squares directly."""
    a, b = (cycles(holonomy(t)) for t in (left, right))
    if list(map(len, a)) != list(map(len, b)):
        return None
    pairing = {u: v for x, y in zip(a, b) for u, v in zip(x, y)}
    charts = [tuple(pairing[x] for x in I)]
    for j in range(2):
        charts.append(compose(right[j], compose(charts[j], left[j])))
    if not all(sorted(f) == list(I) and
               compose(charts[(j+1) % 3], left[j]) == compose(right[j], f)
               for j, f in enumerate(charts)):
        raise ValueError('bad set charts')
    return charts


def plus(x, y):
    return IDX[tuple((i+j) % 4 for i, j in zip(F[x], F[y]))]


def table(t):
    # A root value extends along the first two edges in exactly one way.
    xs = [i for i, v in enumerate(holonomy(t)) if i == v]
    return tuple(tuple(xs.index(plus(x, y)) for y in xs) for x in xs)


def key(tab, addition):
    """The DAG contains only points and, optionally, the addition relation."""
    items = range(len(tab))
    nodes = [Node(str(i), 'point', 'point') for i in items]
    if addition:
        for i, j in combinations_with_replacement(items, 2):
            # Colour by repeated positions only. The three roles are x,y,sum.
            k = tab[i][j]
            colour = f'sum/{i == j}/{k in (i, j)}'
            nodes.append(Node(f'{i}+{j}', colour, 'relation',
                              (('input', str(i)), ('input', str(j)), ('output', str(k)))))
    nodes.append(Node('root', 'set', 'set', tuple(('member', n.key) for n in nodes)))
    return canonical(Graph('root', tuple(nodes)))[0]


def isos(a, b):
    if len(a) != len(b):
        return 0
    items = range(len(a))
    return sum(all(p[a[i][j]] == b[p[i]][p[j]] for i, j in product(items, repeat=2))
               for p in permutations(items))


def compare(cases):
    ts = {n: triangle(ms) for n, ms in cases.items()}
    tabs = {n: table(t) for n, t in ts.items()}
    plain = {n: key(tab, False) for n, tab in tabs.items()}
    rich = {n: key(tab, True) for n, tab in tabs.items()}
    rows = {}
    for a, b in combinations(sorted(ts), 2):
        x, y = ts[a], ts[b]
        rows[a, b] = dict(local=[transport(x, y, i, False) for i in range(3)],
                          set_charts=set_charts(x, y) is not None, set_key=plain[a] == plain[b],
                          additive_charts=transport(x, y), table_maps=isos(tabs[a], tabs[b]),
                          parallax=rich[a] == rich[b])
    return tabs, rows
