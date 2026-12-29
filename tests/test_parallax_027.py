"""Exercise isolation, matched conditions, transfer and certificate integrity."""
from itertools import combinations, permutations
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p027 import benchmark as b, certificate, lab, protocol as p

ROOT = p.HERE.parents[2]
LOG = p.HERE / "calls.jsonl"


def test_plan_and_distinct_instruments():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0028.yaml").read_text())
    assert p.panel_hash() == plan["evaluation_data_sha256"]
    assert len(lab.transfer()) == 24
    canonical = set()
    for _, stations, links in lab.RIGS.values():
        assert len(stations.split("|")) == 5
        assert len(set(links.split())) == 7
        # Every route has size one or two. Complements are uniquely oriented.
        assert all(len(r) in (1, 2) for r in links.split())
        canonical.add(min(tuple(sorted("".join(sorted(perm[int(i)] for i in route))
                                       for route in links.split()))
                          for perm in permutations("01234")))
    assert len(canonical) == len(lab.RIGS) == 9


@pytest.mark.parametrize("rig", lab.HELD)
def test_paired_counterfactuals(rig):
    by_rate = []
    for rate in lab.TARIFFS:
        a = lab.menu(rig, rate, "plain")
        d = lab.menu(rig, rate, "shuffle")
        cols = lab.order(rig, "columns", "shuffle", 5)
        assert cols != list(range(5))
        assert [r[2] for r in d.values()] != list(range(7))
        for price, path, physical, bits in d.values():
            ref = list(a.values())[physical]
            assert (price, path, physical) == ref[:3]
            assert bits == "".join(ref[3][i] for i in cols)
        assert b.base.solve(a)[0] == b.base.solve(d)[0]
        by_rate.append(d)
    assert [r[1:] for r in by_rate[0].values()] == [r[1:] for r in by_rate[1].values()]
    assert [r[0] for r in by_rate[0].values()] != [r[0] for r in by_rate[1].values()]


@pytest.mark.parametrize("fold", lab.INDUSTRIES)
def test_practice_only_and_board_controls(fold):
    rigs = {k.split("_")[0] for k in lab.practice(fold)}
    assert rigs <= set(lab.PRACTICE)
    assert {lab.RIGS[r][0] for r in rigs} == set(lab.INDUSTRIES) - {fold}
    history = [dict(zip(p.SEATS, ("00", "14", "21", "42", "63", "84"), strict=True))]
    for r in p.SEATS:
        own, shared, sham = [p.board(fold, r, a, history) for a in p.ARMS]
        assert len(own) == 1 and own[0] == shared[0] == sham[0]
        assert [x[:3] for x in shared] == [x[:3] for x in sham]
        assert [x[3] for x in shared[2:] + shared[1:2]] == [x[3] for x in sham[1:]]
        assert all(fees == lab.feedback(fold, rule) for _, _, rule, fees in shared)


def test_transfer_cannot_enter_inference(monkeypatch):
    def forbidden(*args):
        raise AssertionError("Access to test data")

    def ask(meta, messages, grammar):
        assert all(r + "_" not in messages[1]["content"] for r in lab.HELD)
        return grammar.split('"')[1]

    monkeypatch.setattr(lab, "transfer", forbidden)
    rounds, teams, full = b.selections(p.run(ask))
    assert set(full) == set(teams) == set(rounds) == set(lab.INDUSTRIES)


def test_only_completed_rounds_reach_other_seats():
    def trace(first):
        inputs = {}

        def ask(meta, messages, grammar):
            inputs[meta["id"]] = meta["input"]
            return first if meta["id"] == "1/healthcare/opening/quotes" else grammar.split('"')[1]

        p.run(ask)
        return inputs

    a, d = trace("00"), trace("04")
    assert not any(a[k] != d[k] for k in a if k.startswith("1/") or "/healthcare/" not in k)
    assert a["2/healthcare/private/tape"] == d["2/healthcare/private/tape"]
    assert a["2/healthcare/shared/tape"] != d["2/healthcare/shared/tape"]


def check_policy(menu, tree, rule, worlds):
    if len(worlds) == 1:
        assert tree == worlds[0]
        return
    fees = {}
    for a, (price, _, _, bits) in menu.items():
        groups = [[i for i in worlds if bits[i] == y] for y in "01"]
        if not all(groups):
            continue
        future = [min((cost for cost, _, _, out in menu.values()
                       if any(out[i] != out[j] for i, j in combinations(group, 2))), default=0)
                  for group in groups]
        fees[a] = 2*price + int(rule[0])*(max(map(len, groups))-1) + int(rule[1])*max(future)
    assert tree[0] == min(fees, key=lambda a: (fees[a], a))
    for bit, sub in enumerate(tree[1:]):
        check_policy(menu, sub, rule, [i for i in worlds if menu[tree[0]][3][i] == str(bit)])


def test_compiler_all_rules_every_branch():
    for m in lab.transfer().values():
        assert lab.policy(m, "00") == b.base.greedy(m)
        for r in lab.RULES:
            check_policy(m, lab.policy(m, r), r, list(range(5)))


@pytest.mark.parametrize("key", ("id", "model", "input", "answer", "ms", "missing", "extra"))
def test_bad_log(tmp_path, key):
    rows = LOG.read_text().splitlines()
    if key == "extra":
        rows.append(rows[0])
    elif key == "missing":
        rows.pop()
    else:
        rows[0] = json.dumps(dict(json.loads(rows[0]), **{key: "bad"}))
    path = tmp_path / "corrupt.jsonl"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        p.replay(path)


def test_live_and_certificate():
    report = b.score()
    assert report["usage"]["calls"] == p.CALLS == 126
    for stage, data in report["stats"].items():
        assert data["total"] == sum(data["industries"].values()) == sum(data["views"].values())
        assert data["total"] == sum(data["roles"].values())
        assert data["regret"] == data["total"] - 6 * report["controls"]["oracle"]
        assert data["team"] >= report["controls"]["oracle"]
    assert certificate.SOURCE.read_text() == certificate.render(report)
    report["stats"]["shared"]["total"] += 1
    assert certificate.SOURCE.read_text() != certificate.render(report)


@pytest.mark.skipif(not shutil.which("lean"), reason="Requires Lean 4.19.0")
def test_kernel():
    certificate.check()


def test_result_and_score_rotation():
    data = b.score()
    assert data["outcome"] == "refutes"
    assert [data["stats"][s]["total"] for s in b.PRIMARY] == [1667, 1730, 1722, 1722]
    assert data["controls"] == dict(oracle=244, cheapest=262, balanced=252, grammar=262)
    rows = {r["id"]: r for r in map(json.loads, LOG.read_text().splitlines())}
    pairs = [(r, rows[k.replace("shared", "scrambled")]) for k, r in rows.items() if "shared" in k]
    assert len(pairs) == 36
    assert all(a["input"] != d["input"] and a["answer"] == d["answer"] for a, d in pairs)
    for f, stages in data["rules"].items():
        for arm in p.ARMS:
            assert stages[arm] == stages[arm + "2"]
            assert data["teams"][f][arm] == data["teams"][f]["opening"]
    assert data["stats"]["shared"]["label_cost"] == 2
    for v, expected in (("plain", 14), ("shuffle", 23)):
        case = data["cases"]["replay_b_" + v]
        assert case["worst"]["03"] == expected
        assert case["physical"]["03"] == 6


def test_strict_comparisons():
    stats = b.score()["stats"]
    s = stats["shared"]
    s.update(total=100, industries=dict.fromkeys(lab.INDUSTRIES, 0),
             views=dict.fromkeys(lab.VIEWS, 0))
    assert b.verdict(stats) == "supports"
    for group in ("industries", "views"):
        for key in s[group]:
            s[group][key] = stats["private"][group][key]
            assert b.verdict(stats) == "refutes"
            s[group][key] = 0


def test_replay_is_self_contained():
    from calibration.hermes_desk.p027 import view
    html = view.build()
    assert "/* DATA */" not in html and "/* STARS */" not in html and "<script src=" not in html
    assert "replay_b_shuffle" in html and "Reconciler" in html
