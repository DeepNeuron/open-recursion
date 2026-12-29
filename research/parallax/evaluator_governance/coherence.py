"""Test one specified policy for a consistent ranking of observed loss vectors."""
from collections import deque
from itertools import permutations, product
from pathlib import Path
import json
import sys

if __package__:
    from .assess import validate, unique_keys
else:
    from assess import validate, unique_keys


def obstruction(nodes, weak, strict):
    """Return a cycle whose first edge must be strict, or None."""
    edges = {v: set() for v in nodes}
    for a, b in weak | strict:
        edges[a].add(b)
    for start, end in sorted(strict):
        paths = {end: [end]}
        queue = deque([end])
        while queue:
            here = queue.popleft()
            if here == start:
                return [start] + paths[here]
            for there in sorted(edges[here]):
                if there not in paths:
                    paths[there] = paths[here] + [there]
                    queue.append(there)
    return None


def check(case, policy):
    validate(case)
    worlds = case['worlds']
    reports = {label for w in worlds.values() for label in w['reports']}
    if not isinstance(policy, dict) or set(policy) != reports:
        raise ValueError('specify exactly one choice per reachable report')
    nodes, weak = set(), set()
    for name, w in worlds.items():
        live = {k: tuple(v) for k, v in w['loss'].items() if v is not None}
        nodes.update(live.values())
        for r in w['reports']:
            a = policy[r]
            if not isinstance(a, str) or a not in case['actions']:
                raise ValueError('unknown action')
            if a not in live:
                return {'status': 'blocked', 'world': name, 'report': r, 'action': a}
            weak.update((live[a], b) for b in live.values())
    strict = {(x, y) for x, y in permutations(nodes, 2)
              if all(i <= j for i, j in zip(x, y))}
    cycle = obstruction(nodes, weak, strict)
    return {'status': 'incoherent' if cycle else 'consistent_ranking_exists',
            'strict_edge_then_return_path': cycle}


def selfcheck():
    # Exhaust all 4^6 assignments of weak and strict edges on ordered
    # pairs of distinct nodes. Compare directly with every 3-level ranking.
    nodes = range(3)
    links = list(permutations(nodes, 2))
    ranks = list(product(nodes, repeat=3))
    total = failed = 0
    for marks in product(range(4), repeat=6):
        weak = {e for e, v in zip(links, marks) if v & 1}
        strict = {e for e, v in zip(links, marks) if v & 2}
        ok = any(all(r[x] <= r[y] for x, y in weak) and all(r[x] < r[y] for x, y in strict)
                 for r in ranks)
        cycle = obstruction(nodes, weak, strict)
        if (cycle is None) != ok:
            raise AssertionError(marks)
        if cycle:
            if (cycle[0], cycle[1]) not in strict or cycle[0] != cycle[-1] or any(
                    e not in strict | weak for e in zip(cycle, cycle[1:])):
                raise AssertionError(cycle)
            failed += 1
        total += 1
    demo = json.loads(Path(__file__).with_name('example.json').read_text())
    if check(demo, {'hold': 'sealed_review', 'proceed': 'sealed_review'})['status'] != 'consistent_ranking_exists':
        raise AssertionError('review example')
    reversal = {'axes': ['exposure', 'delay'], 'actions': ['a', 'b'], 'worlds': {
        'first': {'reports': ['r'], 'loss': {'a': [1, 0], 'b': [0, 1]}},
        'second': {'reports': ['r'], 'loss': {'a': [0, 2], 'b': [1, 0]}}}}
    if check(reversal, {'r': 'a'})['status'] != 'incoherent':
        raise AssertionError('reversal example')
    print(f'{total} graphs checked, {failed} strict cycles, {total-failed} consistent')


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        selfcheck()
    else:
        packet = json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique_keys)
        proposal = json.loads(sys.argv[2], object_pairs_hook=unique_keys)
        print(json.dumps(check(packet, proposal), indent=2))
