"""Offline descriptive audit of a finite, explicitly declared evidence graph.

No inference, model execution, truth adjudication, or operational authority.
"""
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from enum import Enum
from itertools import combinations
from operator import attrgetter


class Kind(str, Enum):
    CLAIM = "claim"
    REPORT = "report"
    SOURCE = "source"


class Relation(str, Enum):
    DEPENDS_ON = "depends-on"
    CONTRADICTS = "contradicts"


def _identifier(value):
    if type(value) is not str or not value or value.strip() != value:
        raise ValueError("identifiers must be nonempty, trimmed strings")


@dataclass(frozen=True)
class Node:
    identifier: str
    kind: Kind

    def __post_init__(self):
        _identifier(self.identifier)
        if not isinstance(self.kind, Kind):
            raise ValueError("kind must be a Kind")


@dataclass(frozen=True)
class Edge:
    origin: str
    target: str
    relation: Relation

    def __post_init__(self):
        _identifier(self.origin)
        _identifier(self.target)
        if not isinstance(self.relation, Relation):
            raise ValueError("relation must be a Relation")


@dataclass(frozen=True)
class Graph:
    nodes: tuple[Node, ...]
    edges: tuple[Edge, ...]

    def __post_init__(self):
        if type(self.nodes) is not tuple or any(type(n) is not Node for n in self.nodes):
            raise ValueError("nodes must be a tuple of Node")
        if type(self.edges) is not tuple or any(type(e) is not Edge for e in self.edges):
            raise ValueError("edges must be a tuple of Edge")
        ids = {n.identifier: n.kind for n in self.nodes}
        if len(ids) != len(self.nodes):
            raise ValueError("duplicate node identifier")
        if len(set(self.edges)) != len(self.edges):
            raise ValueError("duplicate edge")
        for edge in self.edges:
            if edge.relation is Relation.DEPENDS_ON and ids.get(edge.origin) is Kind.SOURCE:
                raise ValueError("declared sources must be terminal in dependency graph")


@dataclass(frozen=True)
class Ancestry:
    identifier: str
    declared_sources: tuple[str, ...]
    unresolved_dependencies: tuple[Edge, ...]


@dataclass(frozen=True)
class Cycle:
    members: tuple[str, ...]
    declared_sources: tuple[str, ...]
    unresolved_dependencies: tuple[Edge, ...]
    declared_internal_contradictions: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class SharedAncestry:
    left: str
    right: str
    declared_sources: tuple[str, ...]


@dataclass(frozen=True)
class Audit:
    cycles: tuple[Cycle, ...]
    ancestry: tuple[Ancestry, ...]
    shared_claim_ancestry: tuple[SharedAncestry, ...]
    unresolved_edges: tuple[Edge, ...]
    declared_contradictions: tuple[tuple[str, str], ...]


def _edge_key(edge):
    return edge.origin, edge.target, edge.relation.value


def _components(adjacency):
    """Return strongly connected components in dependency-first order."""
    reverse = {node: set() for node in adjacency}
    for node, targets in adjacency.items():
        for target in targets:
            reverse[target].add(node)
    seen, order = set(), []
    for root in sorted(adjacency):
        if root in seen:
            continue
        seen.add(root)
        stack = [(root, iter(sorted(adjacency[root])))]
        while stack:
            node, children = stack[-1]
            child = next(children, None)
            if child is None:
                order.append(node)
                stack.pop()
            elif child not in seen:
                seen.add(child)
                stack.append((child, iter(sorted(adjacency[child]))))
    assigned, components = set(), []
    for root in reversed(order):
        if root in assigned:
            continue
        component, pending = {root}, [root]
        while pending:
            node = pending.pop()
            for child in reverse[node] - assigned - component:
                component.add(child)
                pending.append(child)
        assigned.update(component)
        components.append(tuple(sorted(component)))
    # Kosaraju's second pass visits each component before those it points to.
    return reversed(components)


def _internal_contradictions(pairs, members, member_set):
    """Filter the sorted global pairs in order, without scanning other components."""
    if not pairs:
        return
    for node in members:
        # (node,) sorts just before every pair whose first endpoint is node.
        i = bisect_left(pairs, (node,))
        while i < len(pairs) and pairs[i][0] == node:
            pair = pairs[i]
            if pair[1] in member_set:
                yield pair
            i += 1


def _shared_claim_ancestry(claims, ancestry):
    """Compare distinct source sets once and emit pairs in claim ID order."""
    claims_by_sources = defaultdict(list)
    for claim in claims:
        sources = ancestry[claim].declared_sources
        if sources:
            claims_by_sources[sources].append(claim)

    groups = list(claims_by_sources.items())
    groups_by_source = defaultdict(list)
    rows = defaultdict(list)
    for i, (sources, members) in enumerate(groups):
        for left, right in combinations(members, 2):
            rows[left].append(SharedAncestry(left, right, sources))

        # Index only earlier groups. Disjoint groups never meet, and all
        # claim pairs between two groups can share their immutable overlap.
        common = defaultdict(list)
        for source in sources:
            for j in groups_by_source[source]:
                common[j].append(source)
            groups_by_source[source].append(i)
        for j, overlap in common.items():
            shared = tuple(overlap)
            _, earlier = groups[j]
            for a in earlier:
                for b in members:
                    if a < b:
                        rows[a].append(SharedAncestry(a, b, shared))
                    else:
                        rows[b].append(SharedAncestry(b, a, shared))

    # Claim IDs from different groups may interleave.
    by_right = attrgetter("right")
    for left in sorted(rows):
        rows[left].sort(key=by_right)
        yield from rows[left]


def analyze(graph: Graph) -> Audit:
    """Audit declared dependencies only; a source path is not proof."""
    if type(graph) is not Graph:
        raise ValueError("expected an immutable Graph")
    kinds = {node.identifier: node.kind for node in graph.nodes}
    adjacency = {node: set() for node in kinds}
    unresolved, contradictions = [], set()
    missing_by_origin = {node: set() for node in kinds}
    for edge in graph.edges:
        if edge.origin not in kinds or edge.target not in kinds:
            unresolved.append(edge)
            if edge.relation is Relation.DEPENDS_ON and edge.origin in kinds:
                missing_by_origin[edge.origin].add(edge)
        elif edge.relation is Relation.DEPENDS_ON:
            adjacency[edge.origin].add(edge.target)
        else:
            contradictions.add(tuple(sorted((edge.origin, edge.target))))

    # The report needs these pairs in order. Reuse that order for cycle lookups.
    contradictions = tuple(sorted(contradictions))
    ancestry = {}
    representative = {}
    missing_origins = {}
    cycles = []
    for members in _components(adjacency):
        # All members reach the same evidence. External dependencies have
        # already been processed. Paths through different reports can lead
        # to the same evidence, so collect its representative just once.
        member_set = set(members)
        dependencies = set()
        sources = set()
        origins = set()
        for node in members:
            if kinds[node] is Kind.SOURCE:
                sources.add(node)
            if missing_by_origin[node]:
                origins.add(node)
            for target in adjacency[node]:
                if target not in member_set:
                    dependencies.add(representative[target])

        if len(dependencies) == 1 and not sources and not origins:
            # No local additions. Reuse both immutable tuples unchanged.
            owner = dependencies.pop()
            source_ids = ancestry[owner].declared_sources
            missing_edges = ancestry[owner].unresolved_dependencies
        else:
            owner = members[0]
            for target in dependencies:
                sources.update(ancestry[target].declared_sources)
                origins.update(missing_origins[target])
            source_ids = tuple(sorted(sources))
            missing_origins[owner] = tuple(origins)
            missing_edges = tuple(sorted(
                (edge for n in origins for edge in missing_by_origin[n]), key=_edge_key
            ))
        for node in members:
            representative[node] = owner
            ancestry[node] = Ancestry(node, source_ids, missing_edges)

        if len(members) == 1 and members[0] not in adjacency[members[0]]:
            continue
        cycles.append(Cycle(
            members, source_ids, missing_edges,
            tuple(_internal_contradictions(contradictions, members, member_set)),
        ))

    ordered = sorted(ancestry)
    claims = [n for n in ordered if kinds[n] is Kind.CLAIM]
    return Audit(
        tuple(sorted(cycles, key=lambda c: c.members)),
        tuple(ancestry[n] for n in ordered),
        tuple(_shared_claim_ancestry(claims, ancestry)),
        tuple(sorted(unresolved, key=_edge_key)), contradictions,
    )
