"""Adversarial checks for the degree-81 shell and mixed control."""
from copy import deepcopy
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[1]/'research/parallax/math031'
spec = spec_from_file_location('extra_degree', root/'audit.py')
m = module_from_spec(spec)
spec.loader.exec_module(m)


def test_all_certificates():
    m.run()


def test_budget_change_includes_more_than_the_21():
    old = [a for a in m.allowed if 6*sum(a)+m.K(a) <= 80]
    assert len(old) == 563
    new = [a for a in m.allowed if a not in old]
    assert [sum(sum(a) == h for a in new) for h in (9, 11, 13)] == [1, 21, 3]
    assert (0, 0, 0, 9) in new
    extra = {m.K(a) for a in old if sum(a) == 11 and
             (15-m.K(a))//4 > (14-m.K(a))//4}
    assert extra == {3, 7, 11}


def test_tamper_with_equal_norm_and_broken_partition():
    row = m.read('challenge')
    changed = deepcopy(row)
    changed[-1][0][2] *= -1
    assert sum(abs(w) for _, _, w in row[-1]) == sum(abs(w) for _, _, w in changed[-1])
    with pytest.raises(AssertionError):
        m.joint.rule(changed)
    rows = m.read('pairs')
    rows[0] = rows[1]
    with pytest.raises(AssertionError):
        m.cover(rows)


def test_pairing_is_new_and_both_terms_are_essential():
    probe = m.read('challenge')
    v = m.weights()
    groups = [list(map(tuple, r[0])) for r in m.read('pairs')]
    a, b = map(tuple, probe[0])
    assert not any(a in g and b in g for g in groups)
    cost = m.joint.rule(probe)
    assert max(v[a], v[b]) < cost < v[a]+v[b]


def test_subsampling_identity_by_literal_subsets():
    # For every two-type population on seven sites, compare drawing three
    # sites directly with drawing them through all size-five subpopulations.
    for population in product((0, 1), repeat=7):
        for k in range(4):
            def prob(sample):
                return Q(sum(sum(s) == k for s in combinations(sample, 3)), comb(len(sample), 3))
            assert prob(population) == sum(prob(s) for s in combinations(population, 5))/21


def test_redistributing_inside_one_original_pair_cannot_repair_both():
    first, second = m.read('challenge'), m.read('transfer')
    v = m.weights()
    source, receiver = (3, 4, 2, 2), (2, 5, 2, 2)
    assert any(set(map(tuple, r[0])) == {source, receiver} for r in m.read('pairs'))

    def excess(row, moved):
        values = dict(v)
        values[source] -= moved
        values[receiver] += moved
        return sum(values[tuple(a)] for a in row[0]) - m.joint.rule(row)

    deficit, room = excess(first, 0), -excess(second, 0)
    assert 0 < room < deficit
    assert excess(first, deficit) == 0 < excess(second, deficit)
    assert excess(second, room) == 0 < excess(first, room)
    assert deficit-room > Q(42887, 10**9)
