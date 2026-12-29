import json
from pathlib import Path

from research.parallax.self_revision import audit, revision as r


def test_exhaustive_census_and_minimax():
    result = r.report()
    assert result == json.loads(Path(r.__file__).with_name("report.json").read_text())
    audit.audit(result)
    assert [row["forced_violation"] for row in result["census"].values()] == [
        0, 0, 2, 96, 32198
    ]


def test_all_coherent_states_and_smallest_obstruction():
    assert [i for i in range(32) if r.debt(i) == 0] == [0, 7, 25, 30]
    assert all(r.debt(i) == audit.violations(f"{i:05b}") for i in range(32))
    # The only shared correction is 100. Every coherent completion risks a prior truth.
    for family in [(5, 6), (5, 6, 7)]:
        assert all(any(x & ~w for w in family) for x in family)
        assert all(4 & ~w == 0 for w in family)


def test_same_first_report_before_disambiguation():
    for goal, row in r.report()["branches"].items():
        trace = row["staged"]
        assert trace["reports"] == ["00000", "11000", goal]
        assert trace["lost_prior_truths"] == [0, 0, 0]
        assert trace["violations"] == [0, 1, 0]
        assert trace["errors"] == ([3, 1, 0] if goal == "11001" else [4, 2, 0])


def test_preservation_can_force_an_extra_violation_even_with_detours():
    for strict in (True, False):
        assert r.reach(30, 3, 0, strict, True) is None
        assert r.reach(30, 4, 0, strict, True) == [0, 30]
        assert r.reach(30, 2, 1, strict, True) in ([0, 6, 30], [0, 24, 30])
        assert r.reach(30, 3, 0, strict, False) in ([0, 7, 30], [0, 25, 30])
    for via in (7, 25):
        assert r.trace([0, via, 30], 30)["errors"] == [4, 3, 0]
        assert r.trace([0, via, 30], 30)["lost_prior_truths"] == [0, 1, 0]


def test_violations_and_net_gain_are_insufficient():
    c = r.report()["controls"]
    bad, net = c["harmful_same_debt"], c["gain_with_loss"]
    assert bad["violations"] == net["violations"] == [0, 1]
    assert bad["reports"][1][0] == net["reports"][1][0] == "1"
    assert bad["errors"] == [3, 4] and bad["lost_prior_truths"] == [0, 2]
    assert net["errors"] == [4, 1] and net["lost_prior_truths"] == [0, 1]


def test_assumptions_are_necessary():
    c = r.report()["controls"]
    assert c["false_A"]["errors"] == [0, 2]
    assert c["omitted_left"]["errors"] == [3, 3]
    assert c["omitted_left"]["lost_prior_truths"] == [0, 2]
    assert c["wait_then_replace"]["errors"] == [4, 4, 0]
    assert c["wait_then_replace"]["violations"] == [0, 0, 0]
