"""Synthetic exact arithmetic tests; no model or architecture identification."""
from itertools import product

import pytest

from calibration.representation_gluing.gluing import _tree_path, analyze_gluing

VERTICES = ("a", "b", "c")
FACE = ("a", "b", "c")


def signed_sum(walk, edges):
    return sum(edges[(a, b)] if (a, b) in edges else -edges[(b, a)]
               for a, b in zip(walk, walk[1:]))


def test_triangle_ring_has_global_obstruction_but_each_edge_is_satisfiable():
    shifts = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 4}
    for edge, offset in shifts.items():
        report = analyze_gluing(edge, {edge: offset})
        assert report.status == "glues"
    report = analyze_gluing(VERTICES, shifts)
    assert report.status == "obstructed"
    assert report.triangles == ()  # no observed triple overlap
    assert report.global_origins is None
    assert len(report.cycles) == 1
    cycle = report.cycles[0]
    assert cycle.walk[0] == cycle.walk[-1]
    assert cycle.residual == signed_sum(cycle.walk, shifts) == 1


def test_local_cycle_does_not_retrace_the_shared_stem():
    class Parents(dict):
        def __getitem__(self, vertex):
            assert vertex != "root", "walk continued past the common ancestor"
            return super().__getitem__(vertex)

    parent = Parents(root=None, fork="root", left="fork", right="fork")
    assert _tree_path("left", "right", parent) == ("left", "fork", "right")


@pytest.mark.parametrize("tip, walk, residual", [
    ("d", ("d", "e", "b", "c", "d"), -3),
    ("f", ("e", "f", "c", "b", "e"), 3),
])
def test_cycle_ends_at_different_depths_keep_direction_and_sign(tip, walk, residual):
    # The tree reaches tip via c. Its name decides which way the closing
    # edge is traversed. The shared stem a-b belongs to neither walk.
    shifts = {("a", "b"): 7, ("b", "c"): 2, ("b", "e"): 3,
              ("c", tip): 2, ("e", tip): 4}
    report = analyze_gluing(("a", "b", "c", "e", tip), shifts)
    cycle, = report.cycles
    assert cycle.walk == walk
    assert cycle.residual == signed_sum(walk, shifts) == residual


def test_same_edge_data_with_filled_face_is_not_a_cocycle():
    shifts = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 4}
    report = analyze_gluing(VERTICES, shifts, [FACE])
    assert report.status == "not-a-cocycle"
    assert report.triangles[0].residual == 1
    assert report.global_origins is None


def test_exact_cocycle_produces_global_origins():
    shifts = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 5}
    report = analyze_gluing(VERTICES, shifts, [FACE])
    assert report.status == "glues"
    origins = dict(report.global_origins)
    assert all(origins[v] - origins[u] == t for (u, v), t in shifts.items())
    assert report.cycles[0].residual == report.triangles[0].residual == 0


def test_locally_closed_complex_with_remaining_global_hole():
    # A filled abc triangle attached to a separate cde ring at c.
    # Local closure is tested (not vacuous), but the second loop obstructs.
    shifts = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 5,
              ("c", "d"): 4, ("d", "e"): 5, ("c", "e"): 8}
    report = analyze_gluing("a b c d e".split(), shifts, [FACE])
    assert report.status == "obstructed"
    assert all(check.residual == 0 for check in report.triangles)
    assert sorted(check.residual for check in report.cycles) == [0, 1]
    assert all(check.residual == signed_sum(check.walk, shifts) for check in report.cycles)


@pytest.mark.parametrize("with_face", [False, True])
def test_gauge_change_preserves_exact_status_and_residuals(with_face):
    shifts = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 4}
    gauge = {"a": -11, "b": 19, "c": 7}
    transformed = {(u, v): t + gauge[v] - gauge[u] for (u, v), t in shifts.items()}
    faces = [FACE] if with_face else []
    a = analyze_gluing(VERTICES, shifts, faces)
    b = analyze_gluing(reversed(VERTICES), transformed, faces)
    assert (a.status, a.cycles, a.triangles) == (b.status, b.cycles, b.triangles)


def test_input_order_and_orientation_invariant():
    normal = {("a", "b"): 2, ("b", "c"): 3, ("a", "c"): 5}
    flipped = {(v, u): -t for (u, v), t in reversed(list(normal.items()))}
    assert analyze_gluing(VERTICES, normal, [FACE]) == analyze_gluing(
        reversed(VERTICES), flipped, [tuple(reversed(FACE))])


def test_disconnected_forest_is_not_evidence_of_global_coverage():
    report = analyze_gluing(("a", "b", "c", "d"), {("a", "b"): 10})
    assert report.status == "glues"
    assert report.components == 3
    assert report.cycles == report.triangles == ()
    assert dict(report.global_origins) == {"a": 0, "b": 10, "c": 0, "d": 0}


def test_exhaustive_small_triangle_against_analytic_condition():
    for x, y, z in product(range(-2, 3), repeat=3):
        shifts = {("a", "b"): x, ("b", "c"): y, ("a", "c"): z}
        exact = x + y == z
        for filled in (False, True):
            report = analyze_gluing(VERTICES, shifts, [FACE] if filled else [])
            expected = "glues" if exact else "not-a-cocycle" if filled else "obstructed"
            assert report.status == expected
            assert report.cycles[0].residual == x + y - z


def test_large_exact_integers():
    t = 10**100
    report = analyze_gluing(VERTICES, {("a", "b"): t, ("b", "c"): t, ("a", "c"): 2*t})
    assert report.status == "glues"
    assert dict(report.global_origins)["c"] == 2*t


@pytest.mark.parametrize("vertices,edges,faces", [
    ((), {}, []),
    ("abc", {}, []),
    (("a", "a"), {}, []),
    (("a", " "), {}, []),
    (VERTICES, {("a", "a"): 1}, []),
    (VERTICES, {("a", "d"): 1}, []),
    (VERTICES, {("a", "b"): 1.0}, []),
    (VERTICES, {("a", "b"): True}, []),
    (VERTICES, {("a", "b"): 1, ("b", "a"): -1}, []),
    (VERTICES, {("a", "b"): 1}, [FACE]),
    (VERTICES, {}, [("a", "a", "b")]),
    (VERTICES, {("a", "b"): 1, ("b", "c"): 1, ("a", "c"): 2}, [FACE, FACE[::-1]]),
])
def test_invalid_descriptions_fail_closed(vertices, edges, faces):
    with pytest.raises(ValueError):
        analyze_gluing(vertices, edges, faces)


def test_triangulated_annulus_all_local_faces_close_but_holonomy_is_nonzero():
    # Six triangles tile the annulus; every edge is in at least one face.
    # Angular chart shifts wind once around the hole on either boundary.
    # This is a deliberately abstract integer-cochain example, not a model trace.
    vertices = tuple(f"{ring}{i}" for ring in "ab" for i in range(3))
    faces = []
    edges = {}
    for i in range(3):
        j = (i + 1) % 3
        faces.extend([(f"a{i}", f"a{j}", f"b{j}"), (f"a{i}", f"b{i}", f"b{j}")])
        for u, v, t in [(f"a{i}", f"a{j}", 1), (f"b{i}", f"b{j}", 1),
                        (f"a{i}", f"b{i}", 0), (f"a{i}", f"b{j}", 1)]:
            edges[u, v] = t
    report = analyze_gluing(vertices, edges, faces)
    assert report.status == "obstructed"
    assert report.components == 1
    assert len(report.triangles) == 6
    assert all(check.residual == 0 for check in report.triangles)
    assert any(abs(check.residual) == 3 for check in report.cycles)
    assert all(check.residual == signed_sum(check.walk, edges) for check in report.cycles)


def test_different_local_coordinates_can_have_identical_obstructions():
    # Non-identifiability control: a change of chart origins is not new evidence.
    shifts = {("a", "b"): 1, ("b", "c"): 1, ("a", "c"): 1}
    alternative = {("a", "b"): 11, ("b", "c"): -6, ("a", "c"): 4}
    a = analyze_gluing(VERTICES, shifts)
    b = analyze_gluing(VERTICES, alternative)
    assert (a.status, a.cycles) == (b.status, b.cycles)
    assert a.global_origins is b.global_origins is None
