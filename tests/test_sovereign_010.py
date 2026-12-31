"""Regression checks for the synthetic measurement contract."""
import hashlib
import json
from itertools import product

from research.sovereign_010 import experiment as ex
from research.sovereign_010 import instrument as obs


def test_scope_and_frozen_menu():
    path = obs.HERE / 'menu.json'
    record = (obs.HERE.parents[1] / 'prereg/PRE-8610.yaml').read_text()
    assert hashlib.sha256(path.read_bytes()).hexdigest() in record
    assert obs.MENU['ports'] == 7 and obs.MENU['switches'] == 4
    assert obs.MENU['truth'] == [0, 1]
    assert set(obs.MENU['signatures']) == {i for i in range(16) if i.bit_count() in (1, 2)}


def test_full_census():
    result = ex.suite()
    assert json.loads(json.dumps(result)) == json.loads((obs.HERE / 'report.json').read_text())
    c = result['counts']
    assert c['panels'] == c['width3'] + c['width5'] + c['ambiguous'] == 8484
    assert c['exactWithoutTriple'] == 1794
    assert c['ambiguousWithTriple'] == 1214
    for name, n in [('single', 8), ('all', 32)]:
        for tally in result['windows'][name].values():
            assert sum(tally.values()) == c['panels'] * n


def test_nonzero_background_and_return():
    ports = (3, 5, 6, 3, 5, 6, 9)
    for x, background in product(range(2), range(16)):
        assert obs.measure(lambda s: obs.observe(ports, x, s ^ background)) == ports
    bad = iter([(0,) * 7, (1,) * 7, (1,) * 7])
    assert obs.measure(lambda _: next(bad)) is None
    assert obs.measure(lambda _: (None,) * 7) is None
    assert obs.solve(None) == (None, None)
    assert obs.combine((1, 3, 5), [0] * 6) is None


def test_canary_attacks():
    cases = ex.attacks()
    reference = json.loads((obs.HERE / 'independence.ecanary.json').read_text())
    assert json.loads(json.dumps(cases)) == reference['controls']
    assert [r['wrong'] for r in cases] == [False, True, True, True, False, False, False, True]
    assert cases[0]['effects'] == cases[1]['effects']
    assert cases[0]['live'] == cases[1]['live']
    assert cases[0]['truth'] != cases[1]['truth']
    assert cases[4]['answer'] is None
    assert cases[6]['shift'] == 15


def test_no_pair_in_triangle_is_independent():
    t = (3, 5, 6, 3, 5, 6, 9)
    ids, witness = obs.solve(t)
    assert (ids, witness) == ((0, 1, 2), None)
    assert obs.triple(t) is None
    for x, s in product((0, 1), range(16)):
        assert obs.combine(ids, obs.observe(t, x, s)) == x


def test_width_five_and_collision():
    t = (1, 1, 2, 5, 10, 12, 1)
    assert obs.solve(t) == ((0, 2, 3, 4, 5), None)
    t = (1, 2, 1, 1, 1, 12, 1)
    ids, shift = obs.solve(t)
    assert ids is None and shift == 7
    assert all(obs.observe(t, 0, s) == obs.observe(t, 1, s ^ shift) for s in range(16))
