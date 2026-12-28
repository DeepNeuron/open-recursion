"""Exact comparison of tiny, already normalized dependency DAGs (stdlib only).

Colours and completeness are supplied by the reviewer. Never infer them from
file names, source order, rule spelling or locations. See README.md for limits.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import permutations, product
from math import factorial, prod


@dataclass(frozen=True)
class Node:
    key: str
    claim: str
    rule: str
    # Each port is (role, producer key). Repeated occurrences are significant.
    inputs: tuple[tuple[str, str], ...] = ()
    slot: str = ""  # reserved for hypotheses
    scope: str = "outer"


@dataclass(frozen=True)
class Graph:
    root: str
    nodes: tuple[Node, ...]


class BudgetExceeded(Exception):
    """No conclusion about equality follows from an unfinished search."""


def canonical(g, budget=100_000):
    """Return an exact class key and a labelling within this profile."""
    nodes = {n.key: n for n in g.nodes}
    if len(nodes) != len(g.nodes) or g.root not in nodes:
        raise ValueError("duplicate key or missing root")
    groups = defaultdict(list)
    slots = set()
    for n in g.nodes:
        if not all(isinstance(s, str) and s for s in (n.key, n.claim, n.rule, n.scope)):
            raise ValueError("missing colour or key")
        if n.rule == "hyp":
            if not n.slot or n.slot in slots or n.inputs:
                raise ValueError("invalid hypothesis")
            slots.add(n.slot)
        elif n.slot:
            raise ValueError("only hypotheses have slots")
        if any(not role or p not in nodes for role, p in n.inputs):
            raise ValueError("bad port")
        groups[n.key == g.root, n.scope, n.slot, n.claim, n.rule].append(n.key)

    active, done = set(), set()

    def visit(k):
        if k in active:
            raise ValueError("cycle")
        if k not in done:
            active.add(k)
            for _, p in nodes[k].inputs:
                visit(p)
            active.remove(k)
            done.add(k)

    visit(g.root)
    if any(n.key not in done and n.rule != "hyp" for n in g.nodes):
        raise ValueError("detached inference")
    colours = sorted(groups)
    if prod(factorial(len(v)) for v in groups.values()) > budget:
        raise BudgetExceeded
    palette = tuple((c, len(groups[c])) for c in colours)
    best = None
    for blocks in product(*(permutations(groups[c]) for c in colours)):
        order = tuple(k for block in blocks for k in block)
        index = {k: i for i, k in enumerate(order)}
        edges = tuple(tuple(sorted((r, index[p]) for r, p in nodes[k].inputs))
                      for k in order)
        if best is None or edges < best:
            best, labels = edges, order
    return (palette, best), labels


def alignment(a, b):
    """Return one full correspondence, or None. An alignment need not be unique."""
    ka, la = canonical(a)
    kb, lb = canonical(b)
    return dict(zip(la, lb)) if ka == kb else None


@dataclass(frozen=True)
class Family:
    graphs: tuple[Graph, ...]
    exhaustive: bool = False


def compare(a, b):
    """Compare independent, bounded completion families in one fixed profile."""
    if any(x.exhaustive and not x.graphs for x in (a, b)):
        return "inconsistent"
    if not (a.exhaustive and b.exhaustive):
        return "unresolved"
    try:
        left, right = ({canonical(g)[0] for g in x.graphs} for x in (a, b))
    except BudgetExceeded:
        return "unresolved"
    if left.isdisjoint(right):
        return "separated"
    if left == right and len(left) == 1:
        return "identified"
    return "unresolved"


def evaluate(cells, reference):
    """Two routes x two styles. Strict fidelity requires a reviewed singleton per cell."""
    keys = set(product(range(2), repeat=2))
    if set(cells) != keys or set(reference) != keys:
        raise ValueError("need the full square")
    gold = {k: Family((g,), True) for k, g in reference.items()}
    rows = {}
    for name, delta, wanted in (("presentation", (0, 1), "identified"),
                                ("reasoning", (1, 0), "separated"),
                                ("crossed", (1, 1), "separated")):
        tally = Counter()
        for k in sorted(keys):
            other = (k[0] ^ delta[0], k[1] ^ delta[1])
            if other < k:
                continue
            if compare(gold[k], gold[other]) != wanted:
                raise ValueError("reference square fails design or exceeds budget")
            result = compare(cells[k], cells[other])
            tally[result] += 1
            if result == wanted and all(compare(cells[i], gold[i]) == "identified"
                                        for i in (k, other)):
                tally["faithful"] += 1
        rows[name] = dict(tally)
    return rows


def parity(bits):
    x, y, z = bits
    return x ^ y ^ z


def triangle(bits):
    """Lift the three edge matchings to a typed DAG, directed X -> Y -> Z, X -> Z."""
    xy, yz, xz = bits
    nodes = []
    for i in range(2):
        nodes.append(Node(f"x{i}", "X", "seed"))
        nodes.append(Node(f"y{i}", "Y", "lift", (("x", f"x{i ^ xy}"),)))
        nodes.append(Node(f"z{i}", "Z", "combine",
                          (("x", f"x{i ^ xz}"), ("y", f"y{i ^ yz}"))))
    nodes.append(Node("end", "T", "pair", (("item", "z0"), ("item", "z1"))))
    return Graph("end", tuple(nodes))


if __name__ == "__main__":
    counts = Counter()
    for a, b in product(product(range(2), repeat=3), repeat=2):
        matched = alignment(triangle(a), triangle(b)) is not None
        if matched != (parity(a) == parity(b)):
            raise AssertionError((a, b))
        counts["glued" if matched else "obstructed"] += 1
    print(dict(counts))
