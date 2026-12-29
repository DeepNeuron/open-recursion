"""Known-answer synthetic graphs, not an empirical model evaluation."""
from dataclasses import FrozenInstanceError
from itertools import combinations, product

import pytest

from calibration.epistemic_circularity.circularity import (
    Edge, Graph, Kind, Node, Relation, SharedAncestry, analyze,
)


def node(name, kind=Kind.CLAIM):
    return Node(name, kind)


def dep(a, b):
    return Edge(a, b, Relation.DEPENDS_ON)


def contra(a, b):
    return Edge(a, b, Relation.CONTRADICTS)


def audit(nodes, edges):
    return analyze(Graph(tuple(nodes), tuple(edges)))


def test_empty_and_acyclic():
    assert audit([], []).cycles == ()
    result = audit([node("a"), node("b"), node("s", Kind.SOURCE)],
                   [dep("a", "b"), dep("b", "s")])
    assert result.cycles == ()
    assert result.ancestry[0].declared_sources == ("s",)
    assert result.shared_claim_ancestry == (SharedAncestry("a", "b", ("s",)),)


def test_unanchored_cycle_and_self_loop():
    result = audit([node("a"), node("b"), node("c")],
                   [dep("a", "b"), dep("b", "a"), dep("c", "c")])
    assert [c.members for c in result.cycles] == [("a", "b"), ("c",)]
    assert all(c.declared_sources == () for c in result.cycles)


def test_reachable_source_does_not_remove_cycle():
    result = audit([node("a"), node("b"), node("r", Kind.REPORT), node("s", Kind.SOURCE)],
                   [dep("a", "b"), dep("b", "a"), dep("a", "r"), dep("r", "s")])
    assert result.cycles[0].members == ("a", "b")
    assert result.cycles[0].declared_sources == ("s",)
    assert result.shared_claim_ancestry == (SharedAncestry("a", "b", ("s",)),)


def test_reports_share_source_not_independent_evidence():
    nodes = [node("a"), node("b"), node("r1", Kind.REPORT),
             node("r2", Kind.REPORT), node("s", Kind.SOURCE)]
    result = audit(nodes, [dep("a", "r1"), dep("b", "r2"), dep("r1", "s"), dep("r2", "s")])
    assert result.shared_claim_ancestry == (SharedAncestry("a", "b", ("s",)),)
    assert result.cycles == ()


def test_distinct_declared_sources_are_not_certified_independent():
    result = audit([node("a"), node("b"), node("s1", Kind.SOURCE), node("s2", Kind.SOURCE)],
                   [dep("a", "s1"), dep("b", "s2")])
    assert result.shared_claim_ancestry == ()
    assert result.ancestry[0].declared_sources == ("s1",)
    assert result.ancestry[1].declared_sources == ("s2",)


def test_missing_refs_propagate_through_cycle_and_ancestors():
    missing = dep("b", "absent")
    missing_origin = dep("unknown", "a")
    result = audit([node("a"), node("b"), node("c"), node("s", Kind.SOURCE)],
                   [dep("a", "b"), dep("b", "a"), dep("c", "a"),
                    dep("a", "s"), missing, missing_origin, contra("a", "missing")])
    assert result.cycles[0].unresolved_dependencies == (missing,)
    assert result.cycles[0].declared_sources == ("s",)
    assert result.ancestry[2].unresolved_dependencies == (missing,)
    assert set(result.unresolved_edges) == {missing, missing_origin, contra("a", "missing")}


def test_contradictions_are_declared_not_dependencies():
    result = audit([node("a"), node("b"), node("other")],
                   [dep("a", "b"), dep("b", "a"), contra("a", "b"),
                    contra("b", "a"), contra("a", "other"), contra("other", "other")])
    assert result.cycles[0].declared_internal_contradictions == (("a", "b"),)
    assert result.declared_contradictions == (("a", "b"), ("a", "other"), ("other", "other"))
    assert audit([node("a"), node("b")], [contra("a", "b"), contra("b", "a")]).cycles == ()


def test_declared_terminal_reports_do_not_become_sources():
    result = audit([node("a"), node("r", Kind.REPORT)], [dep("a", "r")])
    assert result.ancestry[0].declared_sources == ()


def test_permutation_invariance():
    nodes = [node("a"), node("b"), node("s", Kind.SOURCE)]
    edges = [dep("a", "b"), dep("b", "a"), dep("b", "s"), contra("a", "b")]
    assert audit(nodes, edges) == audit(reversed(nodes), reversed(edges))


@pytest.mark.parametrize("bad", ["", " a", "a ", 1, None])
def test_invalid_identifiers(bad):
    with pytest.raises(ValueError):
        node(bad)


def test_invalid_graph_inputs():
    with pytest.raises(ValueError):
        Graph((node("a"), node("a")), ())
    with pytest.raises(ValueError):
        Graph((node("a"),), (dep("a", "a"), dep("a", "a")))
    with pytest.raises(ValueError):
        Graph([node("a")], ())
    with pytest.raises(ValueError):
        Graph((node("s", Kind.SOURCE),), (dep("s", "a"),))
    with pytest.raises(ValueError):
        Node("a", "claim")
    with pytest.raises(ValueError):
        Edge("a", "b", "depends-on")


def test_frozen_inputs_and_output():
    graph = Graph((node("a"),), ())
    with pytest.raises(FrozenInstanceError):
        graph.nodes = ()
    with pytest.raises(FrozenInstanceError):
        analyze(graph).cycles = ()


def test_all_three_vertex_digraphs_against_transitive_closure():
    names = ("a", "b", "c")
    pairs = tuple(product(names, repeat=2))
    for bits in product((False, True), repeat=len(pairs)):
        arcs = {p for p, bit in zip(pairs, bits) if bit}
        reach = set(arcs)
        for k in names:
            for i in names:
                for j in names:
                    if (i, k) in reach and (k, j) in reach:
                        reach.add((i, j))
        expected = {tuple(j for j in names if (i, j) in reach and (j, i) in reach)
                    for i in names if (i, i) in reach}
        result = audit(map(node, names), (dep(*pair) for pair in sorted(arcs)))
        assert {cycle.members for cycle in result.cycles} == expected


def test_shared_sources_grouped_once_per_claim_pair():
    claims = [node(c) for c in "cba"]
    sources = [node(s, Kind.SOURCE) for s in "zyx"]
    # Two paths from a to x count once. The report r is not a claim.
    nodes = claims + sources + [node("r", Kind.REPORT)]
    edges = [dep("a", "r"), dep("r", "x"), dep("a", "x"), dep("a", "z"),
             dep("b", "y"), dep("b", "z"), dep("c", "z"), dep("c", "x"),
             dep("a", "unknown"), dep("b", "unknown"), contra("b", "x")]
    expected = (SharedAncestry("a", "b", ("z",)),
                SharedAncestry("a", "c", ("x", "z")),
                SharedAncestry("b", "c", ("z",)))
    assert audit(nodes, edges).shared_claim_ancestry == expected
    assert audit(reversed(nodes), reversed(edges)).shared_claim_ancestry == expected


def test_equal_source_sets_reuse_pair_evidence_in_claim_order():
    # a, c and e reach the same sources via different paths. b and d
    # overlap with that group, while f has no declared source.
    nodes = [node(c) for c in "fedcba"] + [node("r", Kind.REPORT)]
    nodes += [node(s, Kind.SOURCE) for s in "wxyz"]
    edges = [dep("a", "r"), dep("c", "r"), dep("r", "x"), dep("r", "w"),
             dep("r", "y"), dep("e", "w"), dep("e", "y"), dep("e", "x"),
             dep("e", "?"), dep("f", "?")]
    edges += [dep(c, s) for c in "bd" for s in "zyx"]
    sources = {"a": "wxy", "c": "wxy", "e": "wxy", "b": "xyz", "d": "xyz"}
    expected = tuple(
        SharedAncestry(a, b, tuple(sorted(set(sources[a]) & set(sources[b]))))
        for a, b in combinations("abcde", 2)
    )
    for result in (audit(nodes, edges), audit(reversed(nodes), reversed(edges))):
        pairs = result.shared_claim_ancestry
        assert pairs == expected
        # Ten pairs need just three immutable tuples, even when the two
        # groups interleave and the same intersection occurs in both orders.
        assert len({id(pair.declared_sources) for pair in pairs}) == 3


def test_disjoint_claims_bound_source_list_reads(monkeypatch):
    from calibration.epistemic_circularity.circularity import Ancestry

    claims = [node(f"claim-{i}") for i in range(40)]
    sources = [node(f"source-{i}", Kind.SOURCE) for i in range(len(claims))]
    edges = [dep(c.identifier, s.identifier) for c, s in zip(claims, sources)]
    # Allow a few reads per claim. Reading both lists for every pair
    # takes n * (n - 1) reads even when no claims share a source.
    reads = 0

    def count_reads(self, name):
        nonlocal reads
        if name == "declared_sources":
            reads += 1
        return object.__getattribute__(self, name)

    with monkeypatch.context() as patch:
        patch.setattr(Ancestry, "__getattribute__", count_reads)
        result = audit(claims + sources, edges)
    assert result.shared_claim_ancestry == ()
    assert reads <= 4 * len(claims)


def test_evidence_flows_between_cycles_in_dependency_order():
    # The cycle (a, z) depends twice on (b, y). Only (a, z) also reaches s.
    # The two missing links point to the same unknown ID from different nodes.
    nodes = [node(n, Kind.REPORT) for n in "zaby"] + [node(s, Kind.SOURCE) for s in "st"]
    missing = (dep("b", "?"), dep("y", "?"))
    edges = [dep("z", "a"), dep("a", "z"), dep("y", "b"), dep("b", "y"),
             dep("z", "y"), dep("a", "b"), dep("b", "t"), dep("a", "s"),
             contra("a", "z"), contra("b", "z"), *missing]
    result = audit(nodes, edges)
    assert result == audit(reversed(nodes), reversed(edges))
    assert [c.members for c in result.cycles] == [("a", "z"), ("b", "y")]
    assert [c.declared_sources for c in result.cycles] == [("s", "t"), ("t",)]
    assert [c.declared_internal_contradictions for c in result.cycles] == [(("a", "z"),), ()]
    assert all(c.unresolved_dependencies == missing for c in result.cycles)
    assert [a.identifier for a in result.ancestry] == list("abstyz")
    assert [a.declared_sources for a in result.ancestry] == [
        ("s", "t"), ("t",), ("s",), ("t",), ("t",), ("s", "t"),
    ]


@pytest.fixture
def edge_key_calls(monkeypatch):
    from calibration.epistemic_circularity import circularity

    calls = []
    key = circularity._edge_key

    def count(edge):
        calls.append(edge)
        return key(edge)

    monkeypatch.setattr(circularity, "_edge_key", count)
    return calls


def test_cycle_collects_missing_dependencies_once(edge_key_calls):
    names = [f"r{i}" for i in range(40)]
    edges = [dep(a, b) for a, b in zip(names, names[1:] + names[:1])]
    missing = dep(names[-1], "unknown")
    result = audit([node(n, Kind.REPORT) for n in names], edges + [missing])
    assert all(a.unresolved_dependencies == (missing,) for a in result.ancestry)
    # One component and the global unresolved edge list, independent of cycle size.
    assert len(edge_key_calls) <= 2


def test_repeated_paths_reuse_inherited_evidence(edge_key_calls):
    # Each diamond rejoins the same evidence via two different reports.
    names = [f"r{i:02d}" for i in range(31)]
    nodes = [node(n, Kind.REPORT) for n in names] + [node("s", Kind.SOURCE)]
    missing = dep(names[0], "?")
    edges = [dep(names[0], "s"), missing]
    for i in range(0, len(names) - 1, 3):
        a, b, c, d = names[i:i + 4]
        edges.extend([dep(b, a), dep(c, a), dep(d, b), dep(d, c)])

    result = audit(nodes, edges)
    for row in result.ancestry[:-1]:
        assert row.declared_sources == ("s",)
        assert row.unresolved_dependencies == (missing,)
    # The initial report and the global list suffice for the entire chain.
    assert len(edge_key_calls) <= 2

    # A new link to the same unknown ID must survive the next join.
    added = dep(names[1], "?")
    updated = audit(nodes, edges + [added])
    assert updated.ancestry[2].unresolved_dependencies == (missing,)
    assert updated.ancestry[-2].unresolved_dependencies == (missing, added)


def test_internal_contradictions_keep_global_order_with_interleaved_cycles():
    # Three cycles (a, d, f), (b, e) and (c). The edge a-b crosses cycles.
    nodes = [node(n, Kind.REPORT) for n in "fedcba"]
    edges = [dep("a", "d"), dep("d", "f"), dep("f", "a"),
             dep("b", "e"), dep("e", "b"), dep("c", "c"),
             contra("d", "f"), contra("c", "c"), contra("a", "f"),
             contra("b", "a"), contra("e", "b"), contra("d", "a"), contra("f", "a")]
    result = audit(nodes, edges)
    assert result == audit(reversed(nodes), reversed(edges))
    assert result.declared_contradictions == (
        ("a", "b"), ("a", "d"), ("a", "f"), ("b", "e"), ("c", "c"), ("d", "f"),
    )
    assert [c.declared_internal_contradictions for c in result.cycles] == [
        (("a", "d"), ("a", "f"), ("d", "f")), (("b", "e"),), (("c", "c"),),
    ]


def test_cycle_lookup_skips_unrelated_pairs():
    from calibration.epistemic_circularity.circularity import _internal_contradictions

    class Pairs:
        # Count indexed reads, including those made by iteration.
        reads = 0

        def __len__(self):
            return len(values)

        def __getitem__(self, index):
            self.reads += 1
            return values[index]

    values = [(f"a{i:03}", "z") for i in range(128)] + [("z", "z")]
    pairs = Pairs()
    assert tuple(_internal_contradictions(pairs, ("z",), {"z"})) == (("z", "z"),)
    assert pairs.reads < len(values) // 2
