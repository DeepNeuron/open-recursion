"""Cross-check simulation with backwards propagation and explicit collisions."""
import json
from pathlib import Path

from research.hephaestus005 import origin as o


def test_search_and_report():
    r = o.report()
    assert json.loads(json.dumps(r)) == json.loads(
        Path(o.__file__).with_name('report.json').read_text())
    assert (r['cost'], r['depth'], r['reads']) == (28, 6, (8, 4, 1))
    assert r['atomic'] == dict(clean=224, alarm=13216, unchanged=1344, wrong=0)
    assert r['split'] == dict(clean=224, alarm=11648, unchanged=1344, wrong=1568)
    assert r['unrestricted'] == dict(clean=224, alarm=13216, unchanged=1344, wrong=1568)


def test_layer_legality_and_depth():
    layers, roots = o.materialize(o.search())
    live = {8, 9}
    waiting = set(range(1, 8))
    for layer in layers:
        wires = [i for g in layer for i in g]
        assert len(set(wires)) == len(wires)
        for c, *ts in layer:
            assert set(ts) <= live
            if len(ts) == 2:
                waiting.remove(c)
                live.add(c)
            else:
                live.remove(c)
    assert live == set(roots) and not waiting
    # Even keeping all previous wires, at least two are needed per gate.
    touched, capacity = 2, 0
    for _ in range(5):
        capacity += touched // 2
        touched = min(9, touched + touched // 2)
    assert capacity == 11 < sum(map(len, layers)) == 13


def test_reverse_influence():
    layers, roots = o.materialize(o.search())
    columns = {i: 0 for i in range(1, 10)}
    for j, t in enumerate(roots):
        columns[t] = 1 << j
    for c, *ts in reversed(sum(layers, [])):
        effects = [columns[i] for i in [c] + ts]
        if len(ts) == 2:
            assert set(effects) == {1, 2, 4}
        else:
            assert effects[0] == 0 and effects[1] in {1, 2, 4}
        for t in ts:
            columns[c] ^= columns[t]
    assert all(columns[i] == 7 for i in range(1, 8))
    assert columns[8] == 1 and columns[9] == 2


def test_decomposition_preserves_clean_semantics_only():
    layers, roots = o.materialize(o.search())
    route = sum(layers, [])
    split = o.pulses(route)
    for y in range(128):
        clean = (y.bit_count() % 2,)*3
        assert o.measure(y, route, roots) == o.measure(y, split, roots) == clean
    for j in range(1, 8):
        x = o.bit(2 if j == 1 else 1)
        y = x ^ o.bit(j)
        assert x in o.A and y in o.B
        for circuit in (route, split):
            i = next(i for i, g in enumerate(circuit) if j in g)
            err = sum(map(o.bit, circuit[i]))
            assert o.measure(x, circuit, roots, (i, err)) == o.measure(y, circuit, roots)


def test_no_correction_or_early_shared_error_guarantee():
    layers, roots = o.materialize(o.search())
    route = sum(layers, [])
    # A helper preparation flip and a two-target failure can collide
    # across classes. Either faulty shot must trigger abstention.
    a = o.measure(1, route, roots, (-1, o.bit(8)))
    b = o.measure(3, route, roots, (0, o.bit(1) | o.bit(9)))
    assert a == b == (0, 1, 1)
    # A change before first contact simply is another valid clean input.
    assert o.measure(1 ^ o.bit(2), route, roots) == (0, 0, 0)
