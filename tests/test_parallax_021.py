"""Tests of the instrument, including a second implementation of outcome counting."""
from itertools import combinations, product
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.p020 import laws
from calibration.hermes_desk.p021 import benchmark as b
from calibration.hermes_desk.p021 import protocol as p

ROOT = Path(__file__).resolve().parents[1]


def test_registration_and_fit():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0020.yaml").read_text())
    assert plan["evaluation_data_sha256"] == p.panel_hash()
    b.check()
    assert set(p.candidates("linked")) == laws.matches("alias", "native")
    assert all(laws.signature(expr, "native") == v for v, expr in p.symbols().items())
    for case, (ids, values, _) in p.CASES.items():
        assert set(p.candidates(case)) == {
            v for v in laws.catalogue().values() if tuple(v[i] for i in ids) == values}
    assert p.fit(((1, 1), (1, -1))) == ()


def independent(case, first, second):
    hits = held = remaining = runs = 0
    for truth in p.candidates(case):
        rivals = [v for v in p.candidates(case) if v[first] == truth[first]]
        runs += 1
        if len(rivals) > 1:
            j = second[truth[first]]
            rivals = [v for v in rivals if v[j] == truth[j]]
            runs += 1
        remaining += len(rivals)
        hits += rivals == [truth]
        held += sum(all(v[k] == truth[k] for v in rivals) for k in p.holdout(case))
    return hits, held, remaining, runs


@pytest.mark.parametrize("case", p.CASES)
def test_fixed_and_adaptive_optima_by_enumeration(case):
    vs = p.candidates(case)
    pool = p.CASES[case][2]
    ref = b.reference(case)
    counts = []
    for i, j in combinations(pool, 2):
        pairs = [(v[i], v[j]) for v in vs]
        counts.append(sum(pairs.count(pair) == 1 for pair in pairs))
    assert (max(counts), sum(counts), len(counts)) == (ref["fixed"], ref["pair_sum"], 45)
    best = 0
    for i in pool:
        readings = [v[i] for v in vs]
        branches = sorted({y for y in readings if readings.count(y) > 1})
        for picks in product([j for j in pool if j != i], repeat=len(branches)):
            plan = dict(zip(branches, picks, strict=True))
            # Equal first readings must use the same follow-up.
            outputs = [(v[i], v[plan[v[i]]] if v[i] in plan else None) for v in vs]
            best = max(best, sum(outputs.count(x) == 1 for x in outputs))
    assert ref["adaptive"] == best
    solved = b.evaluate(case, ref["first"], ref["second"])
    assert solved["identified"] == best > ref["fixed"]
    assert solved["remaining"] >= len(vs)


def test_first_reading_can_reverse_the_right_choice():
    assert b.evaluate("linked", 8, {-1: 3, 1: 16})["identified"] == 6
    assert b.evaluate("linked", 8, {-1: 16, 1: 3})["identified"] == 2
    assert b.evaluate("linked", 8, {-1: 3, 1: 3})["identified"] == 4


def test_exclude_invalid_policies():
    for plan in ({}, {-1: 3}, {-1: 3, 1: 8}, {-1: 3, 1: 0}, {-1: 3, 1: 6},
                 {-1: 3, 1: 16, 3: 19}):
        with pytest.raises(ValueError):
            b.evaluate("linked", 8, plan)
    with pytest.raises(ValueError):
        b.evaluate("linked", 0, {})


def test_observations_restrict_search_and_choices():
    for arm in p.ARMS:
        for order in p.ORDERS:
            for case in p.CASES:
                pool = p.options(case, order)
                args = arm, order, case, "tape"
                _, msgs, _ = p.job(*args)
                prompt = msgs[-1]["content"]
                assert all(str(p.GRID[i]) not in prompt for i in p.holdout(case))
                assert all(str(p.GRID[i]) in prompt for i in pool.values())
                assert ("predicted S" in prompt) == (arm == "predictions")
                assert case not in prompt
                for y, group in p.split(p.candidates(case), pool["A"]).items():
                    if len(group) < 2:
                        continue
                    meta, msgs, grammar = p.job(*args, ("A", y))
                    assert meta["input"] == p.digest([msgs, grammar])
                    assert grammar == "root ::= [BCDEFGHIJ]\n"
                    formulas = msgs[-1]["content"].splitlines()[1].split(" | ")
                    assert set(formulas) == {p.symbols()[v] for v in group}


def test_repeated_run_refused():
    with pytest.raises(ValueError, match="second"):
        p.run(lambda *_: "A")


def test_shuffle_breaks_the_reading_link():
    from calibration.hermes_desk.p021.diagnostics import shuffle
    optimal = b.evaluate("linked", 8, {-1: 3, 1: 16})
    constant = b.evaluate("linked", 8, {-1: 3, 1: 3})
    assert optimal["identified"] > shuffle("linked", optimal) == 4
    assert constant["identified"] == shuffle("linked", constant)


def test_all_saved_paths_and_view():
    from calibration.hermes_desk.p021.view import build
    import json
    report = b.score()
    calls = 0
    for arm in report["arms"].values():
        for roles in arm["rows"].values():
            for seat in p.SEATS:
                for case, row in roles[seat].items():
                    calls += 1 + len(row["second"])
                    expected = independent(case, row["first"], row["second"])
                    assert expected == (row["identified"], row["predicted"], row["remaining"], row["runs"])
                    assert row["identified"] <= row["conditional_ceiling"] <= b.reference(case)["adaptive"]
                    assert row["predicted"] + row["withheld"] == len(p.holdout(case))*row["truths"]
    assert calls == report["usage"]["calls"]
    html = build(report)
    assert "/* STARS */" not in html and "/* DATA */" not in html
    payload, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    assert payload["report"]["usage"] == report["usage"]
    assert len(payload["cases"]) == 6


def test_saved_trace_requires_complete_bound_branches(tmp_path):
    import json
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "bad.jsonl"
    for bad in [rows[:-1], rows + [rows[0]], rows[1:], [rows[0]] + rows[2:],
                [json.dumps({**json.loads(rows[0]), "answer": "Z"})] + rows[1:],
                [json.dumps({**json.loads(rows[0]), "ms": True})] + rows[1:]]:
        path.write_text("\n".join(bad))
        with pytest.raises(ValueError):
            p.replay(path)


def test_most_immediate_hits_can_preclude_full_identification():
    case = "linked"
    hits = {i: b.singles(p.candidates(case), i) for i in p.CASES[case][2]}
    assert max(hits.values()) == 3
    assert {b.after_first(case, i)[1] for i in hits if hits[i] == 3} == {4}
    assert hits[8] == 2 and b.after_first(case, 8)[1] == 6


def test_manifest_and_primary():
    from hashlib import sha256
    from fractions import Fraction
    record = yaml.safe_load((ROOT / "results/RES-0017.yaml").read_text())
    for item in record["reproduction"]["artifacts"]:
        assert sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]
    result = b.score()
    assert result["per_order"] == {"uniform": "1534/15", "fixed": 156, "adaptive": 216}
    primary = result["arms"]["predictions"]
    above = all(n["identified"] > Fraction(1534, 15) for n in primary["orders"].values())
    paired = any(all(primary["rows"][o][s][c]["identified"] > b.reference(c)["fixed"]
                     for o in p.ORDERS) for s in p.SEATS for c in p.CASES)
    assert (result["outcome"] == "supports") == (above and paired)
    assert result["outcome"] == record["outcome"]


def test_same_initial_information_can_hide_lost_adaptation():
    from calibration.hermes_desk.p021.diagnostics import describe
    result = b.score()
    rows = result["arms"]["predictions"]["rows"]
    a, z = (rows[o]["tape"]["linked"] for o in p.ORDERS)
    vs = p.candidates("linked")
    assert p.split(vs, a["first"]) == p.split(vs, z["first"])
    assert (a["identified"], z["identified"]) == (6, 4)
    assert a["changed"] and not z["changed"]
    description = describe(result)
    assert [description[arm]["same_first_partition"] for arm in p.ARMS] == [4, 5]
