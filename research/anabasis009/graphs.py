"""Two enumerations of rooted control graphs. No target operations here.

Zero is stop. Positive addresses name instructions. L/R take success
then end edges. P emits. l/r rewind the corresponding input.
"""
from itertools import combinations_with_replacement, product

BASIC = "LRP"
EXTENDED = BASIC + "lr"


def grow(size, alphabet):
    """Number nodes in order of first reference, starting at entry 1."""
    def visit(rows, known, stopped):
        if len(rows) == size:
            if stopped:
                yield rows
            return
        if len(rows) == known:
            return  # No incoming path to the remaining addresses.
        missing = set(BASIC) - {row[0] for row in rows}
        if len(missing) > size - len(rows):
            return
        for op in alphabet:
            if len(missing) == size - len(rows) and op not in missing:
                continue
            for a in range(min(size, known + 1) + 1):
                seen = max(known, a)
                if op in "LR":
                    for b in range(min(size, seen + 1) + 1):
                        yield from visit(rows + ((op, a, b),), max(seen, b),
                                         stopped or not a or not b)
                else:
                    yield from visit(rows + ((op, a),), seen, stopped or not a)

    yield from visit((), 1, False)


def relabel(rows, root=1):
    """Return the canonical table if every node and stop are reachable."""
    order = [root]
    labels = {0: 0, root: 1}
    result = []
    for i in order:
        op, *edges = rows[i-1]
        for edge in edges:
            if edge not in labels:
                order.append(edge)
                labels[edge] = len(order)
        result.append((op, *(labels[e] for e in edges)))
    if len(order) == len(rows) and any(0 in row for row in rows):
        return tuple(result)
    return None


def tables(size, alphabet):
    """Assign every edge to a sorted multiset of opcodes with every entry.

    Find connectivity before canonicalization. Repeated opcodes can
    produce the same rooted table twice.
    """
    if size < 3:
        return
    seen = set()
    for extra in combinations_with_replacement(alphabet, size - 3):
        ops = tuple(BASIC) + extra
        degree = [2 if op in "LR" else 1 for op in ops]
        for edges in product(range(size+1), repeat=sum(degree)):
            if len(set(edges)) < size or 0 not in edges:
                continue
            rows, pos = [], 0
            for op, n in zip(ops, degree):
                rows.append((op, *edges[pos:pos+n]))
                pos += n
            for root in range(1, size+1):
                if any(j != root and j not in edges for j in range(1, size+1)):
                    continue
                g = relabel(rows, root)
                if g is not None and g not in seen:
                    seen.add(g)
                    yield g


def solve(generate, judges):
    """Each judge exposes just a Boolean function of a proposed graph."""
    remaining = dict(judges)
    solutions, log = {}, []
    for phase, alphabet in (("one-pass", BASIC), ("replay", EXTENDED)):
        for size in range(1, 5):
            hits = {name: [] for name in remaining}
            count = 0
            for graph in generate(size, alphabet):
                count += 1
                for name, accept in remaining.items():
                    if accept(graph):
                        hits[name].append(graph)
            log.append(dict(phase=phase, size=size, submitted=count,
                            accepted={k: len(v) for k, v in hits.items()}))
            for name, graphs in hits.items():
                if graphs:
                    solutions[name] = dict(phase=phase, size=size, graphs=sorted(graphs))
                    del remaining[name]
            if not remaining:
                break
        if not remaining:
            break
    return dict(search=log, solutions=solutions, unresolved=sorted(remaining))
