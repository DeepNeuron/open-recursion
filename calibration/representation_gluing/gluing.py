"""Offline exact gluing of an integer-valued Čech 1-cochain on a finite nerve.

Provenance: ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-17.
Synthetic mathematical instrument; not a measure of verifier independence.
"""
from collections import deque
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Literal, Optional

Edge = tuple[str, str]
Face = tuple[str, str, str]


@dataclass(frozen=True)
class TriangleCheck:
    face: Face
    residual: int


@dataclass(frozen=True)
class CycleCheck:
    # Walk begins with a non-tree edge and closes along the spanning tree.
    walk: tuple[str, ...]
    residual: int


@dataclass(frozen=True)
class GluingReport:
    status: Literal["glues", "obstructed", "not-a-cocycle"]
    vertices: tuple[str, ...]
    tree_edges: tuple[Edge, ...]
    components: int
    triangles: tuple[TriangleCheck, ...]
    cycles: tuple[CycleCheck, ...]
    # Exists only if all overlaps are explained by one set of chart origins.
    global_origins: Optional[tuple[tuple[str, int], ...]]


def _vertices(values: Iterable[str]) -> tuple[str, ...]:
    if isinstance(values, str):
        raise ValueError("vertices must be a collection of chart names")
    names = tuple(values)
    if not names or any(not isinstance(v, str) or not v.strip() for v in names):
        raise ValueError("provide nonblank chart names")
    if len(set(names)) != len(names):
        raise ValueError("duplicate chart name")
    return tuple(sorted(names))


def _simplex(simplex: tuple, size: int, names: set[str]) -> tuple[str, ...]:
    if not isinstance(simplex, tuple) or len(simplex) != size:
        raise ValueError(f"expected an oriented {size}-tuple")
    if any(not isinstance(v, str) or v not in names for v in simplex):
        raise ValueError("simplex contains an undeclared chart")
    if len(set(simplex)) != size:
        raise ValueError("a simplex must have distinct vertices")
    return tuple(sorted(simplex))


def _tree_path(start: str, end: str, parent: dict[str, Optional[str]]) -> tuple[str, ...]:
    """Return the tree path between the endpoints of a non-tree edge."""
    # In a breadth-first forest adjacent vertices differ in depth by at
    # most one. Climb together until the paths meet or are one edge apart.
    left, right = [], []
    while start != end:
        left.append(start)
        right.append(end)
        a, b = parent[start], parent[end]
        if a == end or b == start:
            return (*left, *reversed(right))
        assert a is not None and b is not None
        start, end = a, b
    return (*left, start, *reversed(right))


def analyze_gluing(
    vertices: Iterable[str],
    overlaps: Mapping[Edge, int],
    faces: Iterable[Face] = (),
) -> GluingReport:
    """Check t_uv = x_v - x_u using specified integer translations.

    Each edge is given once in either orientation; reversing its direction
    negates the translation. Faces are declared triple overlaps, never
    inferred from a clique. Each face must include all three edges. Higher
    dimensional simplices do not affect this degree-one exactness check.
    """
    verts = _vertices(vertices)
    names = set(verts)
    if not isinstance(overlaps, Mapping):
        raise ValueError("overlaps must map oriented edges to integer translations")
    edges: dict[Edge, int] = {}
    for edge, shift in overlaps.items():
        u, v = _simplex(edge, 2, names)
        if type(shift) is not int:
            raise ValueError("translations must be exact integers (not booleans)")
        if (u, v) in edges:
            raise ValueError("duplicate overlap, including reversed orientation")
        edges[u, v] = shift if edge == (u, v) else -shift

    def t(u, v):
        return edges[u, v] if u < v else -edges[v, u]

    triangles = set()
    for face in faces:
        a, b, c = _simplex(face, 3, names)
        if (a, b, c) in triangles:
            raise ValueError("duplicate face")
        if any(e not in edges for e in ((a, b), (b, c), (a, c))):
            raise ValueError("a declared triple overlap needs all three edges")
        triangles.add((a, b, c))
    checks = tuple(TriangleCheck((a, b, c), t(a, b) + t(b, c) - t(a, c))
                   for a, b, c in sorted(triangles))

    adjacency = {v: [] for v in verts}
    for u, v in sorted(edges):
        adjacency[u].append(v)
        adjacency[v].append(u)
    # Deterministic spanning forest; each root fixes a free origin to zero.
    potential: dict[str, int] = {}
    parent: dict[str, Optional[str]] = {}
    forest: set[Edge] = set()
    components = 0
    for root in verts:
        if root in potential:
            continue
        components += 1
        potential[root] = 0
        parent[root] = None
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in sorted(adjacency[u]):
                if v in potential:
                    continue
                potential[v] = potential[u] + t(u, v)
                parent[v] = u
                forest.add(tuple(sorted((u, v))))
                queue.append(v)

    # On every non-tree edge, test the constraint against tree origins.
    # The same residual is the signed translation around its fundamental cycle.
    cycles = tuple(
        CycleCheck((u,) + _tree_path(v, u, parent),
                   t(u, v) - (potential[v] - potential[u]))
        for u, v in sorted(set(edges) - forest)
    )
    if any(check.residual != 0 for check in checks):
        status = "not-a-cocycle"  # no class in H^1 can be assigned
    elif any(check.residual != 0 for check in cycles):
        status = "obstructed"  # closed, not exact
    else:
        status = "glues"  # t is a coboundary
    return GluingReport(
        status, verts, tuple(sorted(forest)), components, checks, cycles,
        tuple(sorted(potential.items())) if status == "glues" else None,
    )
