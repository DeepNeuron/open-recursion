from copy import deepcopy
from itertools import permutations, product
import json

import pytest

from research.parallax.orbit129.structure import charts as c
from research.parallax.orbit129.structure import replay as r


def data():
    return json.loads((r.HERE / 'observations.json').read_bytes())


def test_predictions():
    tabs, rows = r.score(data())
    assert len(rows) == 6
    assert {tuple(row['local']) for row in rows.values()} == {(96, 96, 96)}
    assert sorted(row['table_maps'] for row in rows.values()) == [0, 0, 0, 0, 2, 6]
    assert sorted(row['additive_charts'] for row in rows.values()) == [0, 0, 0, 0, 8, 96]
    assert len({c.key(t, False) for t in tabs.values()}) == 1


def test_all_point_renamings():
    tabs, _ = r.score(data())
    for t in (tabs['aspen'], tabs['larch']):
        key = c.key(t, True)
        for p in permutations(range(4)):
            relabeled = tuple(tuple(p.index(t[i][j]) for j in p) for i in p)
            assert c.key(relabeled, True) == key


def test_independent_full_section_enumeration():
    for ms in data()['cases'].values():
        a, b, d = t = c.triangle(ms)
        xs = [(x, y, z) for x, y, z in product(c.I, repeat=3)
              if a[x] == y and b[y] == z and d[z] == x]
        assert len(xs) == 4
        tab = c.table(t)
        for i, j in product(range(4), repeat=2):
            assert tuple(map(c.plus, xs[i], xs[j])) == xs[tab[i][j]]


def test_changed_certificate_keeps_count():
    before = data()
    after = deepcopy(before)
    after['cases']['larch'][2] = before['cases']['aspen'][2]
    tabs, rows = c.compare(after['cases'])
    assert len(tabs['larch']) == 4
    assert rows['aspen', 'larch']['parallax']
    with pytest.raises(ValueError, match='edge mismatch'):
        r.score(after)


def test_missing_evidence_is_not_separation():
    x = data()
    x['cases']['larch'].pop()
    with pytest.raises(ValueError, match='involution'):
        r.score(x)
    with pytest.raises(ValueError, match='residue'):
        c.matrix([0, 0, 0, 4])


def test_bijection_of_solutions_need_not_lift():
    # Two involutions with the same fixed subgroup. Negation is central.
    extra = json.loads((r.HERE / 'supplement.json').read_bytes())
    tabs, rows = r.supplemental(extra)
    assert tabs['elm'] == tabs['juniper']
    row = rows['elm', 'juniper']
    assert row['local'] == [96] * 3
    assert row['parallax'] and row['set_charts'] and row['table_maps'] == 6
    assert row['additive_charts'] == 0


def test_direct_join_of_edge_relations():
    """Cross-check chart propagation without using inverses or return maps."""
    for capture in [data(), json.loads((r.HERE / 'supplement.json').read_bytes())]:
        cases = capture['cases']
        _, rows = c.compare(cases)
        for (a, b), row in rows.items():
            # Find legal pairs of adjacent charts from the defining equation.
            legal = []
            for left, right in zip(c.triangle(cases[a]), c.triangle(cases[b]), strict=True):
                legal.append([(f, g) for f, g in product(c.GL, repeat=2)
                              if all(g[left[x]] == right[f[x]] for x in c.I)])
            for i in range(3):
                triples = [(f, g, h) for f, g in legal[i]
                           for j, h in legal[(i + 1) % 3] if g == j]
                assert len(triples) == row['local'][i]
                closing = set(legal[(i + 2) % 3])
                assert sum((h, f) in closing for f, _, h in triples) == row['additive_charts']
