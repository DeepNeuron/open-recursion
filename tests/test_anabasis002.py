import json
from itertools import permutations
from pathlib import Path

import pytest

from research.anabasis002 import audit, transport as t


def test_live_paths_and_frozen_report():
    p = t.read_panel()
    assert p == {"home": t.ID, "turn": (1, 2, 0, 3), "mirror": (1, 0, 2, 3)}
    assert t.loops(p) == [r + (3,) for r in permutations(range(3))]
    for c in ("slot", "position"):
        assert t.loops(p, (c,)) == [t.ID]
    frozen = Path(t.__file__).with_name("report.json").read_text()
    assert json.dumps(t.report(), sort_keys=True, indent=2) + "\n" == frozen


def test_every_predicate_and_quotient():
    routes = t.loops(t.read_panel())
    expected = audit.audit()
    keys = {"today": int.bit_count, "one_add": bool, "add": bool,
            "write": lambda _: None, "translated": int.bit_count}
    for mode in t.MODES:
        blocks = t.partition(routes, mode)
        assert t.predicates(blocks) == expected[mode]
        for x in t.STATES:
            for y in t.STATES:
                key = keys[mode]
                assert any(x in b and y in b for b in blocks) == (
                    x >> 3 == y >> 3 and key(x & 7) == key(y & 7))


def test_two_additions_first_separate_this_pair():
    route = (1, 0, 2, 3)
    full = lambda x: x & 7 == 7
    assert all(full(a) == full(b) for a, b in t.reachable(1, route, "one_add"))
    assert t.reachable(1, route, "add")[5, 7] == "AC"
    assert full(5) != full(7)
    assert all(full(a) == full(b) for a, b in t.reachable(1, route, "translated"))
    # Elsewhere one addition suffices. Local tests and a global law differ.
    assert t.reachable(5, route, "one_add")[5, 7] == "A"


def test_routes_must_not_be_pooled():
    assert t.report()["pooling"] == dict(any_abc_on_every_route=True,
                                         both_ab_on_one_route=False,
                                         both_ab_after_union=True)


def test_incomplete_or_invalid_inputs():
    with pytest.raises(ValueError):
        t.partition([], "today")
    with pytest.raises(ValueError):
        t.loops({"home": (0, 0, 2, 3)})
    with pytest.raises(ValueError):
        t.loops(t.read_panel(), ())
    with pytest.raises(ValueError):
        t.reachable(0, t.ID, "unrecognized")


def test_anchor_is_a_real_assumption():
    p = dict(t.read_panel(), extra=(0, 1, 3, 2))
    assert len(t.loops(p)) == 24
    assert t.partition(t.loops(p), "write") == [list(t.STATES)]
