from itertools import combinations, product

import pytest

from research.parallax.jurisdiction import checker as j


def can_solve(m, live, extra=()):
    """Search possible decision trees directly, with no trap or greedy calculation."""
    if len({m.bad[w] for w in live}) == 1:
        return True
    tests = [yes for needs, yes in m.probes.values()
             if all(c not in m.bad[w] for c in needs for w in live)]
    tests.extend(m.external[p] for p in extra)
    for yes in tests:
        a, b = live & yes, live - yes
        if a and b and can_solve(m, a, extra) and can_solve(m, b, extra):
            return True
    return False


def replay(m, tree, extra):
    for w in m.worlds:
        node = tree
        while "probe" in node:
            p = node["probe"]
            if p in extra:
                yes = m.external[p]
            else:
                needs, yes = m.probes[p]
                assert needs <= set(node["inside"])
            node = node["yes" if w in yes else "no"]
            assert w in node["worlds"]
        assert set(node["inside"]).isdisjoint(m.bad[w])
        assert set(node["outside"]) <= m.bad[w]
        if node["exact"]:
            assert not node["unresolved"] and set(node["outside"]) == m.bad[w]
        else:
            assert node["unresolved"]
            for p, reason in node["obstruction"].items():
                if "blocked_in" in reason:
                    assert reason["blocked_in"] in node["worlds"]
                    assert reason["requires"] in m.bad[reason["blocked_in"]] & m.probes[p][0]
                else:
                    assert all((x in m.probes[p][1]) == reason["constant"] for x in node["worlds"])


def test_all_cases_and_certificates():
    rows = j.load()
    assert len(rows) == 7
    for row in rows.values():
        m = j.model(row)
        audit = m.audit()
        assert audit["minimal_obstructions"] == row["minimal_obstructions"]
        assert audit["minimum_external_sets"] == row["minimum_external_sets"]
        assert audit["base"]["exact"] == can_solve(m, m.worlds)
        replay(m, audit["base"], [])
        options = sorted(m.external)
        for size in range(len(options) + 1):
            feasible = [list(s) for s in combinations(options, size) if can_solve(m, m.worlds, s)]
            if feasible:
                assert feasible == audit["minimum_external_sets"]
                replay(m, audit["example_plan"], feasible[0])
                break
        else:
            assert audit["example_plan"] is None and not audit["minimum_external_sets"]


def test_pairwise_distinguishability_is_insufficient():
    m = j.model(j.load()["pairwise-is-not-global"])
    for pair in combinations(m.worlds, 2):
        assert can_solve(m, set(pair))
    assert not can_solve(m, m.worlds)
    assert m.plan(["check-a"])["no"]["probe"] == "use-A"


def test_preserve_partial_knowledge_and_ignore_irrelevant_differences():
    m = j.model(j.load()["partial-jurisdiction"])
    assert m.boundary(m.worlds) == {
        "inside": ["issuance"], "outside": ["other-task"], "unresolved": ["current"]
    }
    assert j.model(j.load()["boundary-without-world-identity"]).plan()["exact"]


def test_blocked_signals_cannot_change_the_decision():
    row = j.load()["self-endorsement"]
    before = j.model(row).audit()
    row["probes"][0][2] = ["stale"]
    assert j.model(row).audit() == before
    row["probes"][0][1] = []
    assert j.model(row).plan()["exact"]


def test_all_three_world_two_context_two_probe_models():
    names = ["a", "b", "c"]
    contexts = ["x", "y"]
    needs = [[], ["x"], ["y"], contexts]
    yeses = [list(s) for n in range(4) for s in combinations(names, n)]
    options = list(product(needs, yeses))
    count = 0
    for failures in product(needs, repeat=3):
        for (n1, y1), (n2, y2) in product(options, repeat=2):
            m = j.Model(contexts, list(zip(names, failures)), [["p", n1, y1], ["q", n2, y2]],
                        [["external", ["a"]]])
            result = m.audit()
            base = can_solve(m, m.worlds)
            repaired = can_solve(m, m.worlds, ["external"])
            assert result["base"]["exact"] == base
            assert result["minimum_external_sets"] == ([[]] if base else [["external"]] if repaired else [])
            assert bool(result["minimal_obstructions"]) == (not base)
            count += 1
    assert count == 65_536


def test_omission_can_create_false_certainty():
    row = j.load()["partial-jurisdiction"]
    row["worlds"].pop()
    row["probes"][0][2] = ["complete"]
    assert "current" in j.model(row).plan()["inside"]


@pytest.mark.parametrize("field,value", [
    ("worlds", []), ("contexts", []), ("worlds", [["a", []], ["a", ["A"]]]),
    ("worlds", [["a", ["absent"]]]), ("probes", [["p", ["missing"], []]]),
    ("probes", [["p", [], ["ghost"]]]), ("external", [["use-A", []]]),
    ("external", [["e", ["ghost"]]]),
])
def test_invalid_declarations(field, value):
    row = j.load()["pairwise-is-not-global"]
    with pytest.raises(ValueError):
        j.model(dict(row, **{field: value}))


def test_duplicate_json_key_rejected(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text('[{"id":"x","worlds":[],"worlds":[]}]')
    with pytest.raises(ValueError, match="duplicate"):
        j.load(path)
