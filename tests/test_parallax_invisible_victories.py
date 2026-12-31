import json
from pathlib import Path

from research.parallax.invisible_victories import controllers as c

EDGES = ((0, 1), (0, 2), (0, 3), (1, 2))
MENU = (1, 4)


def test_frozen_census():
    report = json.loads(Path(c.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(c.census())) == report
    assert sum(report["first_failure"].values()) == 6**4 * 21
    assert report["counts"]["beats_copy"] == 1772


def test_inductive_bit_and_overlap():
    one, copy, two, disjoint, witness = c.protocols(EDGES, MENU)
    assert (one, copy, two, disjoint) == (False, False, True, False)
    assert witness["reached"] == [[0, 1, 2], [0, 3]]
    assert c.run(EDGES, (4, 1), (0, 1, 0, 0)) == witness
    assert c.first_failure(EDGES, MENU) == 0
    assert c.run(EDGES, (4, 1), (0, 1, 0, 1)) is None


def test_same_date_and_arbitrarily_long_renewal_streaks():
    a, b = [2, 3, 2, 3], [0, 0, 1, 2]
    for k in range(1, 65):
        assert len(a) == len(b)
        assert all(s >= 2 for s in a[-k:] + b[-k:])
        children = [frozenset(EDGES[path[-1]]) for path in (a, b)]
        audits = [{q for q, _ in c.options(EDGES, MENU, xs)} for xs in children]
        assert all(audits) and audits[0].isdisjoint(audits[1])
        for path in (a, b):
            path.append(5 - path[-1])
            assert path[-1] in EDGES[path[-2]]


def test_delayed_failure_and_perfect_current_signal():
    e = ((0, 1), (0, 3), (0, 1), (2, 3))
    assert c.first_failure(e, (1, 2)) == 5
    assert c.first_failure(e, (2, 4)) != 1
    assert c.first_failure(e, (2, 5)) == 1
    assert c.protocols(e, (1, 3))[:4] == (True,) * 4
