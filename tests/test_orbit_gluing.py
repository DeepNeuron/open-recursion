import json
from copy import deepcopy
from dataclasses import replace

import pytest

from research.parallax.orbit129.comparison.compare import alignment
from research.parallax.orbit129.gluing.replay import (
    HERE, PANEL, REVISION, analyze, digest, graph, interface, sections, unfold, wiring,
)


def inputs():
    return json.loads((HERE / 'observations.json').read_bytes())['cases']


def test_frozen_panel():
    raw = json.loads((HERE / 'observations.json').read_bytes())
    assert raw['panel'] == digest(HERE / 'Panel.lean') == PANEL
    assert raw['revision'] == REVISION
    assert {(c['argumentRecovery'], c['assertionGraph']) for c in raw['cases'].values()} == {
        ('not_performed', 'unresolved')}
    assert analyze(raw['cases']) == {
        'X': 64, 'Y': 64, 'Z': 64, 'identified': 32, 'separated': 32, 'unfolded_equal': 64}


def test_obstruction_and_repair():
    a, b, c = (inputs()[k]['inputs'] for k in ('elm', 'ash', 'lime'))
    local, joint = sections(wiring(a), wiring(b))
    assert list(map(len, local)) == [2, 2, 1]
    assert joint == []
    assert not alignment(graph(a), graph(b))
    assert unfold(graph(a)) == unfold(graph(b))
    assert sections(wiring(a), wiring(c))[1] == [(0, 1, 0)]
    assert alignment(graph(a), graph(c))['y0'] == 'y1'


def test_index_order_and_spelling_are_not_graph_colours():
    g = graph(inputs()['ash']['inputs'])
    h = replace(g, root='@'+g.root, nodes=tuple(
        replace(n, key='@'+n.key, inputs=tuple((r, '@'+k) for r, k in reversed(n.inputs)))
        for n in reversed(g.nodes)))
    assert alignment(g, h)
    assert not alignment(h, graph(inputs()['elm']['inputs']))


@pytest.mark.parametrize('key,ports', [
    ('end', ['z1', 'z0']), ('x1', ['5', '5']), ('y1', ['6', 'x0']),
    ('z1', ['7', 'y1', 'x1']), ('z0', ['7', 'x0', 'y0', 'y0']),
])
def test_malformed_control(key, ports):
    bad = inputs()
    bad['elm']['inputs'][key] = ports
    with pytest.raises(ValueError):
        analyze(bad)


def test_missing_data_is_not_an_obstruction():
    bad = inputs()
    del bad['elm']
    with pytest.raises(ValueError, match='panel'):
        analyze(bad)


def test_interface_keeps_indices():
    expr = ['pi', 'foo', 'explicit', ['sort', ['zero']], ['bound', 0]]
    renamed = deepcopy(expr)
    renamed[1] = 'bar'
    assert interface(expr) == interface(renamed)
    renamed[-1][1] = 1
    assert interface(expr) != interface(renamed)


def test_every_overlap_is_essential_for_each_obstructed_pair():
    from itertools import product
    wires = [wiring(c['inputs']) for c in inputs().values()]
    checked = 0
    for a, b in product(wires, repeat=2):
        local, joint = sections(a, b)
        if joint:
            continue
        # Removing any one boundary equality makes compatibility possible.
        failures = {(u != p, v != q, w != r)
                    for (_, u, w), (_, p, v), (_, q, r) in product(*local)}
        assert (False, False, False) not in failures
        assert {(True, False, False), (False, True, False), (False, False, True)} <= failures
        checked += 1
    assert checked == 32
