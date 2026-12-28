"""Adversarial edits to frozen proof ports. No network or Lean required."""
import json

import pytest

from research.parallax.orbit129.multioutput.cut import (
    census, contract, cyclic, read, reentry, signature, verify,
)
from research.parallax.orbit129.multioutput.replay import (
    HERE, PANEL, digest, roots, score, unpack, wrapper,
)


def observations():
    return json.loads((HERE / 'observations.json').read_bytes())


def graph(name):
    return unpack(observations()['cases'][name])


def view(g):
    outputs = roots(g)
    region = read(g)[0].keys() - {g['root']}
    return region, outputs, contract(g, region, outputs)


def test_registered_panel():
    assert digest(HERE / 'Panel.lean') == PANEL
    assert score(observations()) == (64, 4)


def test_independent_cycle_oracle():
    assert census() == (32767, 7434)


def test_clone_is_visible_only_to_joint_trace_of_the_two_outputs():
    a, b = wrapper(graph('shared')), wrapper(graph('separate'))
    assert a['local'] == b['local']
    assert a['joint'] != b['joint']
    assert a['shared'] and not b['shared']


def test_crossed_matching_evades_every_single_output_check():
    a, b = graph('oak'), graph('bay')
    region, outputs, expected = view(a)
    _, _, crossed = view(b)
    assert {k for k in expected if expected[k] != crossed[k]} == {'trace'}
    assert verify(a, region, outputs, crossed) == 'reject'
    assert verify(a, region, outputs, expected) == 'preserved'


def test_partial_evidence_abstains():
    g = graph('fir')
    region, outputs, expected = view(g)
    assert verify(g, region, outputs, {}) == 'unresolved'
    g['events'][0]['inputs'][0]['status'] = 'unknown'
    assert verify(g, region, outputs, expected) == 'unresolved'


def test_occurrence_identity_includes_the_outputs():
    a, b = graph('oak'), graph('twice')
    assert signature(a, roots(a)) != signature(b, roots(b))
    assert len(set(roots(b))) == 1
    ev, _, _ = read(b)
    out = list(dict.fromkeys(roots(b)))
    kept = contract(b, ev.keys() - {b['root']}, out)
    assert kept['routes'] == (0, 0)


@pytest.mark.parametrize('attack', ['merge', 'swap', 'drop', 'index', 'input', 'split'])
def test_reject_malformed_witness(attack):
    g = graph('oak')
    region, outputs, candidate = view(g)
    if attack == 'merge':
        candidate['routes'] = (0, 0)
    elif attack == 'swap':
        candidate['routes'] = (1, 0)
    elif attack == 'drop':
        candidate['consumers'].pop()
    elif attack == 'index':
        candidate['consumers'][0]['index'] = 3
    elif attack == 'input':
        candidate['inputs'].pop()
    else:
        candidate['trace'] = tuple(signature(g, [k])[0] for k in outputs)
    assert verify(g, region, outputs, candidate) == 'reject'


def test_event_order_is_irrelevant_but_interface_order_is_explicit():
    g = graph('elm')
    region, outputs, candidate = view(g)
    g['events'].reverse()
    assert contract(g, region, outputs) == candidate
    swapped = outputs[::-1]
    remapped = contract(g, region, swapped)
    assert remapped['routes'] == (1, 0)
    assert verify(g, region, swapped, remapped) == 'preserved'
    assert verify(g, region, outputs, remapped) == 'reject'


def test_return_path_blocks_atomicity_even_with_both_outputs_exported():
    g = graph('chain')
    events, _, edges = read(g)
    region = set(roots(g))
    assert reentry(edges, region) and cyclic(edges, region)
    with pytest.raises(ValueError, match='exterior return'):
        contract(g, region, roots(g))
    larger = events.keys() - {g['root']}
    assert not reentry(edges, larger) and not cyclic(edges, larger)
    assert contract(g, larger, roots(g))['routes'] == (0, 1)


def test_long_return_and_one_way_branch():
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5)]
    assert reentry(edges, {0, 4})
    assert not reentry(edges, {0, 5})


def test_two_safe_blocks_can_conflict():
    from research.parallax.orbit129.multioutput.cut import batch

    def event(i, ps):
        return dict(id=i, kind='application', reference='f', type='X',
                    inputs=[dict(role='argument', index=j, producer=p,
                                 status='present') for j, p in enumerate(ps)])

    # The final consumer keeps all four sources visible in their own slots.
    g = dict(root=4, status='projected', profile='proof-ports-v1', interface=[],
             events=[event(0, []), event(1, []), event(2, [0, 1]),
                     event(3, [0, 1]), event(4, [0, 1, 2, 3])])
    left, right = ({0, 2}, [0, 2]), ({1, 3}, [1, 3])
    for edit in (left, right):
        views, order = batch(g, [edit])
        assert len(views) == 1 and order[-1] == 4
    with pytest.raises(ValueError, match='joint cycle'):
        batch(g, [left, right])
    with pytest.raises(ValueError, match='overlapping'):
        batch(g, [left, left])
    views, order = batch(g, [({0, 1}, [0, 1]), ({2, 3}, [2, 3])])
    assert order == (('block', 0), ('block', 1), 4)
    assert views[1]['trace'][0][-1][0][-1] == ('anchor', 0)
