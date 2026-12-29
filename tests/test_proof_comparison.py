"""Synthetic controls only. No Orbit readings are imported."""
from dataclasses import replace
from itertools import product

import pytest

from research.parallax.orbit129.comparison.compare import (
    Family, Graph, Node, alignment, canonical, compare, evaluate, parity, triangle,
)


def example(direct="a"):
    return Graph("z", (
        Node("a", "P", "hyp", slot="1"),
        Node("b", "P", "hyp", slot="2"),
        Node("x", "Q", "step", (("left", "a"), ("right", "b"))),
        Node("z", "T", "finish", (("via", "x"), ("extra", direct))),
    ))


def named(g):
    return Graph("_" + g.root, tuple(
        replace(n, key="_" + n.key, inputs=tuple((r, "_" + p)
                                                for r, p in reversed(n.inputs)))
        for n in reversed(g.nodes)))


def full(g):
    return Family((g,), True)


def test_closure_and_equal_binder_types_do_not_determine_direct_uses():
    a, b = example(), example("b")
    assert alignment(a, named(a)) == {n.key: "_" + n.key for n in a.nodes}
    assert alignment(a, b) is None
    assert compare(full(a), full(named(b))) == "separated"
    for ports in ((("extra", "x"), ("via", "a")),
                  (("via", "x"), ("extra", "a"), ("extra", "a"))):
        new = replace(a.nodes[-1], inputs=ports)
        assert alignment(a, Graph("z", a.nodes[:-1] + (new,))) is None


def test_ambiguity_exhaustion_and_inconsistency():
    a, b = example(), example("b")
    assert compare(full(a), Family((a, named(a)), True)) == "identified"
    block = Family((a, b), True)
    assert compare(block, full(a)) == compare(block, block) == "unresolved"
    assert compare(block, full(triangle((0, 0, 0)))) == "separated"
    assert compare(Family((b,)), full(a)) == "unresolved"
    assert compare(Family(()), full(a)) == "unresolved"
    assert compare(Family((), True), full(b)) == "inconsistent"
    many = Graph("r", tuple(Node(str(i), "P", "seed") for i in range(9)) +
                 (Node("r", "T", "pair", tuple(("item", str(i)) for i in range(9))),))
    assert compare(full(many), full(many)) == "unresolved"


def test_invalid_graphs_fail_closed():
    a = example()
    for bad in (a.nodes + a.nodes[:1], a.nodes[1:],
                (replace(a.nodes[0], slot="2"),) + a.nodes[1:],
                a.nodes + (Node("q", "Q", "ghost"),),
                a.nodes[:-1] + (replace(a.nodes[-1], inputs=(("loop", "z"),)),)):
        with pytest.raises(ValueError):
            canonical(Graph("z", bad))


def test_separate_axes_and_false_passes():
    a, b = example(), example("b")
    ref = {(0, 0): a, (0, 1): named(a), (1, 0): b, (1, 1): named(b)}
    good = {k: full(g) for k, g in ref.items()}
    scores = evaluate(good, ref)
    assert scores["presentation"] == {"identified": 2, "faithful": 2}
    assert scores["reasoning"] == scores["crossed"] == {"separated": 2, "faithful": 2}
    constant = evaluate(dict.fromkeys(ref, full(a)), ref)
    assert constant["presentation"] == {"identified": 2, "faithful": 1}
    assert constant["reasoning"] == {"identified": 2}
    style = evaluate({k: full((a, b)[k[1]]) for k in ref}, ref)
    assert style["presentation"] == {"separated": 2}
    assert style["reasoning"] == {"identified": 2}
    swap = evaluate({k: full((b, a)[k[0]]) for k in ref}, ref)
    assert swap["reasoning"] == {"separated": 2}
    good[0, 0] = Family((a, b), True)
    assert all(row["unresolved"] == 1 for row in evaluate(good, ref).values())
    with pytest.raises(ValueError):
        evaluate(good, dict.fromkeys(ref, a))


def test_all_binary_transports_and_local_matches():
    for a, b in product(product(range(2), repeat=3), repeat=2):
        # Each edge separately admits a relabelling of its two endpoint fibres.
        for u, v in zip(a, b):
            assert any(x ^ u == v ^ y for x, y in product(range(2), repeat=2))
        match = alignment(triangle(a), triangle(b))
        assert (match is not None) == (parity(a) == parity(b))
        if match:
            x, y, z = (int(match[k][1]) for k in ("x0", "y0", "z0"))
            assert (x ^ y, y ^ z, x ^ z) == tuple(i ^ j for i, j in zip(a, b))
