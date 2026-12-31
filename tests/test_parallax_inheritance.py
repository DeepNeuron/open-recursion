import json
from pathlib import Path
from itertools import product

from research.parallax.inheritance import census as c, interventions as a


def test_counts():
    data = c.summarize()
    assert data == json.loads(Path(c.__file__).with_name("counts.json").read_text())
    assert data['narrow'][2] == [30, 30]
    assert data['wide'][2] == [30, 0]
    assert data['wide'][4][1] == 120
    assert data['feasible_by_size'][-1] == [10, 0]


def test_interventions():
    data = dict(narrow=a.run(False), wide=a.run(True), narrow_on_wide=a.run(False, True))
    assert json.loads(json.dumps(data)) == json.loads(Path(c.__file__).with_name("controls.json").read_text())
    for w in ['narrow', 'wide']:
        d = data[w]
        assert d['intact'] == d['cases'] > d['blank']
        assert d['flips'] == d['changed_routes'] * 16
        assert d['valid_flips'] == d['valid_route_changes'] * 16 > 0
        assert d['separable'] == d['rows']
        assert d['bypass_flips'] == 0
        assert d['bypass_replacements'] == d['replacements_tested']
    assert data['narrow_on_wide']['intact'] == 5200


def test_ambiguity_and_witnesses():
    for wide, size in [(False, 5), (True, 8)]:
        marks = c.scheme(wide)
        assert len(set(marks.values())) == size
        cells = a.lookup(marks, wide)
        assert all(len({a for _, a in items}) == 1 for items in cells.values())
        assert max(map(len, cells.values())) == (4 if wide else 1)
    assert len(cells[0, (1, 1)]) == 4
    assert all(action == (1, 1) for _, action in cells[0, (1, 1)])


def test_relations():
    for x, y in product(c.GRID, repeat=2):
        adjacent = [(i-j) % 5 in (1, 4) for i, j in zip(x, y)]
        assert c.compatible([x, y], True) == (not any(adjacent))
        nearby = all(i == j or a for i, j, a in zip(x, y, adjacent))
        assert c.compatible([x, y], False) == (not nearby or x == y)


def test_no_narrow_table_can_be_repaired_by_a_new_decoder():
    cells = a.lookup(c.scheme(False), True)
    assert any(len({a for _, a in items}) > 1 for items in cells.values())
