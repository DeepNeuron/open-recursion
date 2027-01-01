import json
from itertools import combinations, product
from pathlib import Path

import pytest

from calibration.hermes_desk.policy_discovery import discovery as d


def test_exhaustive_report():
    report = json.loads((Path(d.__file__).parent / "report.json").read_text())
    assert json.loads(json.dumps(d.audit())) == report
    assert report["policies"] == 2**6 * 3**4 * 4 == 20736
    assert report["priority_orders"] == 24
    assert report["transitive_pairs_but_not_priority"] == 24 * (3**4 * 4 - 1)
    assert report["priority_recovery_depths"] == {"11": 24}
    assert max(map(int, report["recovery_depths"])) == 16
    assert max(map(int, report["certification_depths"])) == 11


def test_star_premise_for_every_binary_partition():
    expected = {(menu, "".join(marked)) for menu in d.MENUS
                for k in range(len(menu)+1) for marked in combinations(menu, k)}
    seen = set()
    for probe, table, neighbors in d.first_probe_stars():
        assert probe not in seen
        seen.add(probe)
        assert len(neighbors) == 10 and d.contraction(table)
        count = d.instrument(table)[0](*probe)
        for i, alt in neighbors.items():
            assert [j for j, (x, y) in enumerate(zip(table, alt)) if x != y] == [i]
            assert not d.contraction(alt)
            assert d.instrument(alt)[0](*probe) == count
    assert seen == expected and len(seen) == 72


def test_bottom_swap_defeats_naive_eleven_neighbor_argument():
    for order in d.RANKS.values():
        x = d.priority(order)
        y = d.priority(order[:2] + order[3] + order[2])
        assert d.contraction(x) and d.contraction(y)
        assert [m for m, a, b in zip(d.MENUS, x, y) if a != b] == [
            "".join(sorted(order[2:]))]


def test_pair_twins_opposite_predictions_and_robust_sign():
    x = d.priority("ABCD")
    y = x[:-1] + ("D",)
    readers = [d.instrument(t) for t in (x, y)]
    for read, _ in readers:
        assert d.promised_order(read) == "ABCD"
        for pair in d.PAIRS:
            read(pair, pair[0])
    assert readers[0][1] == readers[1][1]
    history = readers[0][1][:]
    assert [read("ABCD", "AB") for read, _ in readers] == [1, 2]
    compatible = []
    for table in product(*d.MENUS):
        read, _ = d.instrument(table)
        if all(read(m, p) == n for m, p, n in history):
            compatible.append(table)
    assert len(compatible) == 324
    assert len(set(compatible).intersection(d.RANKS)) == 1
    for menu in d.MENUS:
        for marked in d.marker_sets(menu):
            margins = [2*d.instrument(t)[0](menu, marked) - len(menu) + 1
                       for t in compatible]
            assert d.signs(d.infer(history), menu, marked) == {
                (n > 0) - (n < 0) for n in margins}


def test_passive_control_and_marker_dependence():
    assert d.attacks() == dict(flat_candidates=20736, pair_only_candidates=324,
                               held_out_retained=dict(predicted=1, reactive=2))


@pytest.mark.parametrize("row", [
    ("A", "A", 0), ("AB", "X", 0), ("AB", "AA", 1),
    ("AB", "", 1), ("AB", "A", True), ("AB", "A", -1),
    ("ABC", "AB", 0), ("AB", "A", 2),
])
def test_malformed_or_impossible(row):
    with pytest.raises(ValueError):
        d.infer([row])


def test_narrowing_never_silently_resets():
    first = ("ABCD", "AB", 1)
    second = ("ABCD", "BC", 1)
    assert d.infer([first, first, second])["ABCD"] == {"B"}
    with pytest.raises(ValueError, match="inconsistent"):
        d.infer([first, second, ("ABCD", "B", 1)])


def test_exploratory_no_cardinality_promise():
    from calibration.hermes_desk.policy_discovery import subsets

    assert subsets.audit() == ({"AB": 2, "ABC": 3, "ABCD": 3}, 27)
    for menu in d.MENUS:
        for keep in subsets.subsets(menu):
            assert subsets.decode(menu, lambda p: len(set(p) & set(keep))) == keep
    # Each count is individually feasible, yet AB=2 and BC=0 disagree on B.
    with pytest.raises(ValueError, match="no fixed subset"):
        subsets.decode("ABCD", {"AB": 2, "BC": 0, "ACD": 1}.__getitem__)
