"""An arithmetic oracle built without the benchmark's filters or group lookup."""
import json
from itertools import product

import pytest

from calibration.hermes_desk.policy_evidence import benchmark as b


def direct(w):
    a, b1, c, d, u, v = w
    totals = (a + c + v, b1 + d + u)
    q = (totals[0], totals[1] - u)
    e = (totals[0] - v, totals[1])
    if u and v and a + c == b1 + d:
        label = "reversal"
    elif (q[0] == q[1]) != (e[0] == e[1]):
        label = "tie_change"
    else:
        label = "stable"
    return totals, q, e, label


def test_all_filters_and_census():
    assert b.WORLDS == tuple(product(range(2), repeat=6))
    for w in b.WORLDS:
        a, q, e, label = direct(w)
        assert [b.score(w, p) for p in "AQE"] == [a, q, e]
        assert b.label(w) == label == b.change(e, q)
        assert (q == e) == (w[4:] == (0, 0))
    assert b.audit() == {
        "worlds": 64, "classes": {"reversal": 6, "tie_change": 28, "stable": 30},
        "summaries": 24, "ambiguous_summaries": 7, "ambiguous_worlds": 30,
        "ambiguous_classes": {"reversal": 5, "tie_change": 15, "stable": 10},
        "resolving_queries": {"C4": 7}, "raw_histories": 256,
        "replay_items": 208, "histories_per_item": {"1": 192, "4": 16},
    }


def test_observational_twins():
    first, second = (1, 1, 1, 0, 1, 0), (1, 1, 0, 0, 1, 1)
    assert direct(first) == ((2, 2), (2, 1), (2, 2), "tie_change")
    assert direct(second) == ((2, 2), (2, 1), (1, 2), "reversal")
    assert b.solutions(b.groups()[((2, 2), (2, 1))]) == [
        dict(labels=["reversal", "tie_change"], query="C4",
             branches={"0": "tie_change", "1": "reversal"})]


def test_minimal_query_and_full_tree_from_public_view():
    public, key = b.generate("active", 20)
    answers = []
    for row in public:
        a, q = row["A"], row["Q"]
        # Shared controls must have 0..2 wins. Try both candidate C4 values.
        branches = {}
        for v in range(2):
            c = a[0] - v
            if 0 <= c <= 2:
                x, y = q[1] - q[0], a[1] - c
                branches[str(v)] = ("reversal" if x < 0 < y else
                                    "tie_change" if (x == 0) != (y == 0) else "stable")
        labels = set(branches.values())
        ask = len(labels) > 1
        answers.append(dict(id=row["id"], labels=list(labels),
                            query="C4" if ask else None, branches=branches if ask else {}))
    assert b.grade(key, answers)["correct"] == 24
    for answer in answers:
        if answer["query"] is None:
            answer["query"] = "C4"
        else:
            answer["branches"]["0"], answer["branches"]["1"] = (
                answer["branches"]["1"], answer["branches"]["0"])
    assert b.grade(key, answers)["correct"] == 0


def test_replay_from_public_rows_including_unchanged_controls():
    public, key = b.generate("replay", 1)
    answers = []
    for row in public:
        p, r, s, t = row["ledger_C_T"]
        w = tuple(int(val == "pass") for val in (*p, *r, s[1], t[0]))
        _, q, e, label = direct(w)
        choices = dict(Q=q, E=e)
        histories = [i+j for i, j in product("QE", repeat=2)
                     if (choices[i], choices[j]) == row["reports_C_T"]]
        answers.append(dict(id=row["id"], histories=histories, label=label))
    assert sum(len(row["histories"]) for row in answers) == 256
    assert b.grade(key, answers)["correct"] == 208
    forced = [dict(row, histories=row["histories"][:1]) for row in answers]
    assert b.grade(key, forced)["correct"] == 192
    # A sensitivity warning on every ledger fails even with perfect attribution.
    assert b.grade(key, [dict(row, label="reversal") for row in answers])["correct"] == 24


def test_discovery_does_not_assume_a_timeout_policy():
    public, key = b.generate("discovery", 2)
    reversals = []
    for row in public:
        assert set(row) == {"id", "ledger_C_T", "reports_C_T", "scored_per_arm", "prompt"}
        assert "exclu" not in row["prompt"].lower()
        target, = key["answers"][row["id"]]
        left, right = row["reports_C_T"]
        if (left[0]-left[1]) * (right[0]-right[1]) < 0:
            assert target["observed"] == "reversal"
            reversals.append(target["possible_omissions"])
        rows = row["ledger_C_T"]
        totals = tuple(col.count("pass") for col in zip(*rows))
        assert target["assigned"] == totals
        for report, possible in zip(row["reports_C_T"], target["possible_omissions"]):
            loss = tuple(x-y for x, y in zip(totals, report))
            assert possible and possible == [i for i, pair in enumerate(rows, 1)
                                             if tuple(int(x == "pass") for x in pair) == loss]
    assert len(reversals) == 12
    assert sum(len(x) > 1 and len(y) > 1 for x, y in reversals) == 4
    with pytest.raises(ValueError):
        b.grade(key, [])


@pytest.mark.parametrize("track,size", [("discovery", 208), ("replay", 208), ("active", 24)])
def test_masking_and_deduplication(track, size):
    public, key = b.generate(track, 42)
    assert (public, key) == b.generate(track, 42)
    assert len({r["id"] for r in public}) == size
    assert len({json.dumps(dict(r, id=None)) for r in public}) == size
    assert not set(key["answers"]).intersection(b.generate(track, 43)[1]["answers"])
    for row in public:
        assert not set(row).intersection({"label", "labels", "query", "branches",
                                          "histories", "seed", "answers", "possible_omissions"})


def test_denominator_and_repeated_fields():
    public, key = b.generate("active", 7)
    uid = public[0]["id"]
    ok = dict(id=uid, **key["answers"][uid][0])
    result = b.grade(key, [ok])
    assert result["total"] == 24 and result["correct"] == 1 and len(result["missing"]) == 23
    assert b.grade(key, [dict(ok, labels=ok["labels"] * 2)])["wrong"] == [uid]
    for rows in [[ok, ok], [ok, {"id": uid}], [{"id": "other"}], [{}]]:
        with pytest.raises(ValueError):
            b.grade(key, rows)
    with pytest.raises(ValueError):
        json.loads('{"id":"a","id":"b"}', object_pairs_hook=b.unique)
