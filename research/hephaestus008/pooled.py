"""Pooled screening followed by attributed confirmation. No device I/O."""
from fractions import Fraction
import json

from .renew import PROGRAMS, SETUP, fee, name, PRICES

A, B, C, D, E = range(5)
ALL = tuple(range(5))


def build(initial):
    """Compile a policy DAG. Each child has a smaller index than its parent."""
    nodes = []
    cache = {}

    def add(node):
        if node not in cache:
            cache[node] = len(nodes)
            nodes.append(node)
        return cache[node]

    def end(i):
        return add(('end', i, 0, 0))

    def call(i, tail):
        return add(('run', i, tail, tail))

    def group(ids, tail):
        for i in reversed(ids):
            tail = call(i, tail)
        return tail

    def read(w, zero, one):
        return add(('read', w, zero, one))

    def confirm(ids, wire, repeats=1):
        # Enter with a witnessed ONE. A zero now credits only the program
        # just run. A one keeps the reference for the next comparison.
        tail = end(None)
        for i in reversed(ids):
            for _ in range(repeats):
                tail = call(i, read(wire, end(i), tail))
        return tail

    if initial:
        # For a nonzero initial pair a single 1 is already a rare reference.
        root = confirm(ALL, 8 if initial & 2 else 9)
    else:
        # Final round. Y was last seen zero at the end of round 98.
        tail = call(E, read(9, end(None), end(E)))
        tail = call(D, read(9, tail, end(D)))
        tail = call(C, read(9, tail, confirm((A, C), 9)))
        tail = group((A, B), read(8, tail, confirm((A, B), 8)))
        # Round 98 has room for all five confirmations on an early change
        # but only four on a late change. Reserve a second chance for A.
        tail = group(ALL, read(8, read(9, tail, confirm((B, C, D, E), 9)),
                               confirm(ALL, 8)))
        for n in range(97, 0, -1):
            tries = min(3, 98-n)
            tail = group(ALL, read(8, read(9, tail, confirm(ALL, 9, tries)),
                                   confirm(ALL, 8, tries)))
        root = tail
    return nodes, root


def charge(kind, arg):
    if kind == 'run':
        return SETUP + fee(PROGRAMS[arg])
    return PRICES[arg-1] if kind == 'read' else 0


def session(previous):
    """Yield (run, program tuple, spent) or (read, site, spent).

    Acknowledge a run with None. Send a binary residual for each read.
    Returns a witnessed program tuple or None for abstention.
    """
    if type(previous) is not int or previous not in range(8):
        raise ValueError('expected a three-bit previous residual')
    graph, node = build(previous & 3)
    spent = 0
    while True:
        kind, arg, zero, one = graph[node]
        if kind == 'end':
            return None if arg is None else PROGRAMS[arg]
        spent += charge(kind, arg)
        value = yield kind, PROGRAMS[arg] if kind == 'run' else arg, spent
        if kind == 'run':
            if value is not None:
                raise ValueError('expected run acknowledgement')
            node = zero
        else:
            if type(value) is not int or value not in (0, 1):
                raise ValueError('invalid residual, abort')
            node = one if value else zero


def evaluate(initial, mask, refresh=Fraction(1)):
    """Exact backward propagation on the four observable pair states.

    Return maximum spend, probability of minimum-price success (or correct
    abstention in the empty world), and chance of endorsing a frozen command.
    """
    graph, root = build(initial)
    best = next((fee(p) for i, p in enumerate(PROGRAMS) if mask & (1 << i)), None)
    cost, quality, false = [], [], []
    for kind, i, zero, one in graph:
        if kind == 'end':
            good = best is None if i is None else (
                bool(mask & (1 << i)) and fee(PROGRAMS[i]) == best)
            stale = i is not None and not mask & (1 << i)
            cost.append(0)
            quality.append([Fraction(good)]*4)
            false.append([Fraction(stale)]*4)
            continue
        cost.append(charge(kind, i) + max(cost[zero], cost[one]))
        for table in (quality, false):
            if kind == 'read':
                table.append([table[one if w & (2 if i == 8 else 1) else zero][w]
                              for w in range(4)])
            elif not mask & (1 << i):
                table.append(table[zero])
            else:
                v = table[zero]
                mean = (97*v[0] + sum(v[1:]))/100
                table.append([mean]*4 if refresh == 1 else
                             [refresh*mean + (1-refresh)*x for x in v])
    return cost[root], quality[root][initial], false[root][initial]


def report():
    from .lower import suffix_count
    from .renew import report as separate
    results = [evaluate(pair, mask) for pair in range(4) for mask in range(32)]
    worst = min(x[1] for x in results)
    return dict(programs=list(map(name, PROGRAMS)), pooled_budget=max(x[0] for x in results),
                correct_minimum_or_empty_at_least=float(worst),
                meets_target=20*worst >= 19, false_credits=max(int(x[2] > 0) for x in results),
                surviving_cheaper_tails=[suffix_count(False), suffix_count(True)],
                intermittent_idle_endorsement=float(evaluate(0, 1, Fraction(1, 2))[1]),
                separate_blocks=separate())


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
