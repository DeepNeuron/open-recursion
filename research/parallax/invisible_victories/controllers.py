"""Forward search over actual (inherited bit, regime) pairs."""

import json
import sys
from collections import Counter
from itertools import combinations, product

STATES = range(4)
PAIRS = tuple(combinations(STATES, 2))
MENUS = tuple(combinations(range(1, 8), 2))
START = frozenset((0, 2))
ROUTES = tuple(product(range(2), repeat=4))


def answer(audit, state):
    return (audit >> state) & 1


def run(edges, tests, route=None, first=0):
    """Infer the necessary output for each (bit, reply). Stop on conflict.

    route=None requires forwarding the verdict. Otherwise use the four
    supplied next bits in order (00,01,10,11).
    """
    output = [None] * 4
    reached = [set(), set()]
    todo = [(first, s) for s in START]
    while todo:
        m, s = todo.pop()
        if s in reached[m]:
            continue
        reached[m].add(s)
        slot = 2*m + answer(tests[m], s)
        need = int(s >= 2)
        if output[slot] is not None and output[slot] != need:
            return None
        output[slot] = need
        successor = need if route is None else route[slot]
        for t in edges[s]:
            todo.append((successor, t))
    return dict(tests=tests, route=route, first=first, outputs=output,
                reached=[sorted(group) for group in reached])


def protocols(edges, menu):
    # Relabel unrestricted codes so that the first is 0. Verdict codes are fixed.
    for audit in menu:
        result = run(edges, (audit, audit), (0,) * 4)
        if result:
            return True, True, True, True, result
    copy = any(run(edges, tests, None, first)
               for tests in product(menu, repeat=2) for first in (0, 1))
    witness = None
    for tests in product(menu, repeat=2):
        for route in ROUTES:
            result = run(edges, tests, route)
            if result:
                witness = result
                left, right = result["reached"]
                if set(left).isdisjoint(right):
                    return False, copy, True, True, witness
    return False, copy, bool(witness), False, witness


def options(edges, menu, support):
    """Possible audits followed by all nonempty next beliefs, given exact output."""
    for audit in menu:
        branches = []
        for reply in (0, 1):
            states = [s for s in support if answer(audit, s) == reply]
            if len({s >= 2 for s in states}) > 1:
                break
            if states:
                branches.append(frozenset(t for s in states for t in edges[s]))
        else:
            yield audit, branches


def first_failure(edges, menu):
    """0 means sustainable. Explore only beliefs reachable by valid local audits."""
    todo = [START]
    graph = {}
    while todo:
        belief = todo.pop()
        if belief in graph:
            continue
        graph[belief] = list(options(edges, menu, belief))
        for _, children in graph[belief]:
            todo.extend(children)
    live = set(graph)
    for step in range(1, len(graph) + 1):
        keep = {b for b in live if any(live.issuperset(c) for _, c in graph[b])}
        if START not in keep:
            return step
        if keep == live:
            return 0
        live = keep
    raise AssertionError("finite descent did not terminate")


def rows():
    for edges in product(PAIRS, repeat=4):
        for menu in MENUS:
            one, copy, two, disjoint, witness = protocols(edges, menu)
            failure = first_failure(edges, menu)
            yield edges, menu, (one, copy, two, disjoint, failure), witness


def encode(edges, menu, row):
    return "".join(str(sum(1 << s for s in pair)) + "," for pair in edges) + \
        ",".join(map(str, (*menu, *map(int, row))))


def census():
    counts = Counter()
    examples = {}
    failures = Counter()
    for edges, menu, row, witness in rows():
        one, copy, two, disjoint, failure = row
        if ((one and not (copy and disjoint)) or ((copy or disjoint) and not two)
                or (two and failure)):
            raise AssertionError((edges, menu, row))
        failures[str(failure)] += 1
        for key, flag in (
            ("total", True), ("one_symbol", one), ("copy", copy),
            ("two_symbols", two), ("disjoint", disjoint), ("unlimited", not failure),
            ("beats_copy", two and not copy), ("overlap_required", two and not disjoint),
            ("needs_more", not failure and not two)):
            counts[key] += int(flag)
            if key in ("beats_copy", "overlap_required", "needs_more") and flag:
                examples.setdefault(key, dict(edges=edges, menu=menu, witness=witness))
    return dict(counts=counts, first_failure=failures, examples=examples)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for edges, menu, row, _ in rows():
            print(encode(edges, menu, row))
    else:
        print(json.dumps(census(), sort_keys=True, indent=2))
