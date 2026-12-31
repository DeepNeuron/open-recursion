"""Regression tests for temporal evidence and direct ancestry."""
from fractions import Fraction as F
import json
from pathlib import Path

import pytest

from research.anabasis012 import experiment, reader, simulator


def test_registered():
    result = experiment.run()
    assert json.loads(json.dumps(result)) == json.loads(
        Path(experiment.__file__).with_name("report.json").read_bytes())
    assert result["failures"] == []
    assert result["worlds"] == 200 and result["distinct_orders"] == 98
    assert result["isolations_by_world"] == {0: 74, 1: 66, 2: 60}
    assert result["counts"]["fragment_checks"] == 3200
    assert result["counts"]["prefixes_including_full"] == 772
    assert result["counts"]["single_false_certainty"] == 69
    assert result["counts"]["single_contradiction"] == 31


def test_two_shortcuts_and_order_of_evidence():
    chain = reader.closure([(0, 1), (1, 2), (2, 3)])
    p = F(1, 4)
    assert reader.factor(chain, p) == {
        frozenset({2}): F(9, 16), frozenset({0, 2}): F(3, 16),
        frozenset({1, 2}): F(3, 16), frozenset({0, 1, 2}): F(1, 16)}
    for prefix in [((0, 1), (1, 0)), ((1, 0), (0, 1))]:
        assert reader.factor(chain, p, prefix) == {frozenset({0, 2}): 1}
    assert reader.factor(chain, p, ((0, 1),))[frozenset({0, 2})] == F(3, 4)


def test_unobserved_is_not_zero_and_reset_is_possible():
    p = F(1, 2)
    rows = (frozenset(),)*3
    assert len(reader.condition((None,)*3, p)) == 8
    assert reader.condition(rows, p) == {frozenset(): 1}
    assert reader.factor(rows, p) == {frozenset(): 1}
    with pytest.raises(ValueError):
        reader.split((None,)*3)


def test_reject_cyclic_nontransitive_and_contradictory_evidence():
    for bad in (({1}, {0}, set()), ({1}, {3}, set())):
        with pytest.raises(ValueError):
            reader.split(bad)
        with pytest.raises(ValueError):
            reader.condition(bad, F(1, 2))
    rows = reader.closure([(0, 1), (1, 3)])
    with pytest.raises(ValueError):
        reader.factor(rows, F(1, 2), ((0, True), (0, False)))
    with pytest.raises(ValueError):
        reader.condition(rows, F(1, 2), ((1, False),))


def test_fork_merge_does_not_force_clock_order():
    edges = {(0, 1), (0, 2), (1, 3), (2, 3)}
    a, b = ((0, 1, 2), edges), ((0, 2, 1), edges)
    assert all(simulator.pulse(a, i) == simulator.pulse(b, i) for i in range(3))
    rows = reader.closure(edges)
    order, required, optional = reader.split(rows)
    assert (1, 2) not in order and (2, 1) not in order
    assert required == {1, 2} and optional == {0}


def test_each_optional_source_has_an_indistinguishable_twin_without_its_probe():
    for world in simulator.worlds():
        sched, edges = world
        rows = reader.closure(edges)
        for i in reader.split(rows)[2]:
            twin = sched, edges ^ {(i, 3)}
            assert simulator.truth(twin) != simulator.truth(world)
            for j in range(3):
                assert simulator.pulse(world, j) == simulator.pulse(twin, j)
                assert (simulator.pulse(world, j, True) != simulator.pulse(twin, j, True)) == (i == j)


def test_hidden_relay_fools_even_isolations():
    # A fourth earlier event 4 is outside the reader's archive and clamp set.
    # Compare visible A -> now with A -> hidden -> now.
    def observe(hidden, source, clamp):
        on = {source}
        for i, j in ([(0, 4), (4, 3)] if hidden else [(0, 3)]):
            if i in on and (not clamp or j not in {0, 1, 2}):
                on.add(j)
        return on - {4, source}

    for i in range(3):
        for clamp in (False, True):
            assert observe(True, i, clamp) == observe(False, i, clamp)
    rows = tuple(observe(True, i, False) for i in range(3))
    assert reader.factor(rows, F(1, 4)) == {frozenset({0}): 1}
