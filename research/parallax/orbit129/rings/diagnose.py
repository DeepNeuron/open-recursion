"""Minimum unsafe subfamilies of disjoint atomic regions in a finite DAG."""
from collections import deque
from graphlib import CycleError, TopologicalSorter


def precedence(edges, regions):
    """Follow the ORIGINAL edges, even through a region we might leave split."""
    owner = {}
    for i, region in enumerate(regions):
        if not region:
            raise ValueError('empty region')
        for x in region:
            if x in owner:
                raise ValueError('overlapping regions')
            owner[x] = i
    dag = TopologicalSorter()
    children = {}
    for u, v in edges:
        children.setdefault(u, set()).add(v)
        dag.add(v, u)
    try:
        dag.prepare()
    except CycleError as exc:
        raise ValueError('source must be acyclic') from exc
    follows = [set() for _ in regions]
    for i, region in enumerate(regions):
        # Require a real exit, so internal edges alone create no self-loops.
        seen = {v for x in region for v in children.get(x, ()) if owner.get(v) != i}
        todo = list(seen)
        while todo:
            v = todo.pop()
            if v in owner:
                follows[i].add(owner[v])
            for w in children.get(v, ()):
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
    return follows


def minimum_failure(edges, regions):
    """Return region indices around one shortest directed cycle, or ()."""
    adj = precedence(edges, regions)
    best = ()
    for start in range(len(adj)):
        parent = {start: None}
        queue = deque([start])
        while queue:
            v = queue.popleft()
            if start in adj[v]:
                path = []
                while v is not None:
                    path.append(v)
                    v = parent[v]
                if not best or len(path) < len(best):
                    best = tuple(reversed(path))
                break
            for w in sorted(adj[v]):
                if w not in parent:
                    parent[w] = v
                    queue.append(w)
    return best
