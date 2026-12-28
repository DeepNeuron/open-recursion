"""Adversarial checks for graph propagation."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import pytest

root = Path(__file__).resolve().parents[1]/'research/parallax/math032'
spec = spec_from_file_location('network', root/'audit.py')
m = module_from_spec(spec)
spec.loader.exec_module(m)


def test_exact():
    cap, lower, disjoint, parts, failures, _ = m.replay(m.read('weighted'), m.read('labels'))
    assert cap-lower < m.Q(2, 10**6)
    assert disjoint > m.Q(5241, 10000) > cap
    assert parts[-1] == 17 and failures == [23, 22]


def test_equal_norm_wrong_sign():
    w, row = next(item for item in m.read('weighted') if len(item[0]) == 2)
    before = sum(abs(z) for _, _, z in row[-1])
    row[-1][0][2] *= -1
    assert sum(abs(z) for _, _, z in row[-1]) == before
    with pytest.raises(AssertionError):
        m.rule(w, row)


def test_swapped_profile_weights():
    w, row = next(item for item in m.read('weighted') if len(set(item[0])) == 2)
    with pytest.raises(AssertionError):
        m.rule(w[::-1], row)


def test_omitted_charge():
    with pytest.raises(AssertionError):
        m.replay(m.read('weighted')[1:], m.read('labels'))


def test_cycle_control():
    assert max(m.components([(0,1), (1,2), (2,3)])) == 4
    with pytest.raises(AssertionError, match='cycle'):
        m.components([(0,1), (1,2), (2,3), (3,0)])
