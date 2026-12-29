"""Test treatment isolation, strict choice, physical replay and actual learning."""
from itertools import permutations
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p028 import benchmark as b, certificate, diagnostic, lab, panel_check
from calibration.hermes_desk.p028 import protocol as p

LOG = p.HERE / "calls.jsonl"
ROOT = p.HERE.parents[2]


def test_plan():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0029.yaml").read_text())
    assert plan["evaluation_data_sha256"] == p.panel_hash()
    assert len(set(lab.RULES)) == 30
    for fold in lab.INDUSTRIES:
        assert len(lab.practice(fold)) == 2
        assert all(r in lab.PRACTICE and lab.RIGS[r][0] != fold for r in lab.practice(fold))


@pytest.mark.parametrize("rig", lab.RIGS)
def test_minimal_changes_and_switches(rig):
    assert lab.PANEL[rig] == panel_check.select(rig)
    base, price, wire = [lab.menu(rig, c) for c in lab.CONDITIONS]
    assert sum(v[0] != price[k][0] for k, v in base.items()) == 1
    assert all(v[1:] == price[k][1:] for k, v in base.items())
    assert all(v[0] == wire[k][0] for k, v in base.items())
    assert sum(x != y for k, v in base.items() for x, y in zip(v[3], wire[k][3])) == 1
    roots = []
    for c in lab.CONDITIONS:
        m = lab.menu(rig, c)
        assert len({row[0] for row in m.values()}) == 7
        best, tree, root, _ = lab.optimum(rig, c)
        assert best == max(lab.exact.costs(m, tree))
        assert lab.LETTERS.index(root) == panel_check.unique(
            [r[1] for r in m.values()], [r[0] for r in m.values()])
        roots.append(root)
    assert len(set(roots)) == 3


def test_no_held_out_feedback(monkeypatch):
    original = lab.grade

    def fenced(rig, rule):
        assert rig in lab.PRACTICE
        return original(rig, rule)

    lab.feedback.cache_clear()
    monkeypatch.setattr(lab, "grade", fenced)
    books = p.run(lambda meta, messages, grammar: grammar.split('"')[1])
    b.freeze(books)
    lab.feedback.cache_clear()


def test_rotation_and_round_boundary():
    history = [dict(zip(p.SEATS, ("CB", "BC", "GF", "NL", "FC", "LN"), strict=True))]
    for f in lab.INDUSTRIES:
        for s in p.SEATS:
            own, shared, control = [p.board(f, s, arm, history) for arm in p.ARMS]
            assert own == shared[:1] == control[:1]
            assert [r[:3] for r in shared] == [r[:3] for r in control]
            assert [r[3] for r in shared[2:] + shared[1:2]] == [r[3] for r in control[1:]]

    def trace(initial):
        inputs = {}

        def ask(meta, messages, grammar):
            inputs[meta["id"]] = meta["input"]
            return initial if meta["id"] == "1/healthcare/opening/quotes" else grammar.split('"')[1]
        p.run(ask)
        return inputs

    x, y = trace("CB"), trace("CL")
    assert all(x[k] == y[k] for k in x if k.startswith("1/") or "/healthcare/" not in k)
    assert x["2/healthcare/private/tape"] == y["2/healthcare/private/tape"]
    assert x["2/healthcare/shared/tape"] != y["2/healthcare/shared/tape"]


def test_every_stable_tree_survives_reversal_and_every_tie_has_witness():
    for k in lab.HELD:
        for c in lab.CONDITIONS:
            original = lab.menu(k, c)
            cols = (3, 0, 1, 4, 2)
            changed = lab.menu(k, c, list(reversed(range(7))), cols)
            build = lab.compiler(changed)
            for rule in lab.RULES:
                result = b.check_witness(k, c, rule)
                left = lab.physical(original, result["policy"])
                right = lab.physical(changed, build(rule)[0], cols)
                assert (left == right) == result["invariant"]


def test_all_column_permutations():
    original = lab.menu("replay", "wire")
    for cols in permutations(range(5)):
        m = lab.menu("replay", "wire", cols=cols)
        build = lab.compiler(m)
        for rule in lab.RULES:
            old = lab.trial("replay", "wire", rule)["policy"]
            assert lab.physical(original, old) == lab.physical(m, build(rule)[0], cols)


def test_twin_obstruction_even_when_identification_and_cost_are_perfect():
    m = {"A": (1, "0", 0, "10"), "B": (1, "0", 1, "10")}
    build = lab.compiler(m)
    for r in lab.RULES:
        tree, checks = build(r)
        assert lab.exact.costs(m, tree) == [1, 1]
        assert checks[0][-1] == ["A", "B"]


def test_cost_invariance_is_weaker_than_strategy_invariance():
    assert diagnostic.audit("ward", "wire") == dict(
        trees=2, worst=[14], spreads=[0, 0, 7, 2, 0])
    for k in lab.HELD:
        for c in lab.CONDITIONS:
            assert diagnostic.audit(k, c)["worst"] == [lab.optimum(k, c)[0]]


@pytest.mark.parametrize("field", ("id", "input", "answer", "model", "out_tokens", "short", "extra"))
def test_reject_corrupt_log(tmp_path, field):
    rows = LOG.read_text().splitlines()
    if field == "short":
        rows.pop()
    elif field == "extra":
        rows.append(rows[0])
    else:
        rows[0] = json.dumps(dict(json.loads(rows[0]), **{field: "invalid"}))
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        p.replay(path)


def test_registered_outcome():
    r = b.score()
    assert r["usage"]["calls"] == 126
    assert r["outcome"] == "refutes"
    assert [r["stats"][a]["pass_all"] for a in b.PRIMARY] == [5, 2, 0, 0]
    assert [rule for rule, d in r["catalog"].items() if d["pass_all"] == 6] == ["FC", "FG"]
    assert r["stats"]["shared"]["team"]["pass_all"] == 5
    assert all(r["teams"][f][a] == r["teams"][f]["opening"]
               for f in lab.INDUSTRIES for a in p.ARMS)
    assert r["practice_winner"]["pass_all"] == 6
    assert r["stats"]["shared"]["stable"] == 24
    for key, row in r["stats"].items():
        assert sum(row["roles"].values()) == row["pass_all"] == sum(row["industries"].values())
    assert all(r["rules"][f]["shared"] == r["rules"][f]["scrambled"] for f in lab.INDUSTRIES)


@pytest.mark.skipif(not shutil.which("lean"), reason="Requires Lean 4.19.0")
def test_lean():
    certificate.check()
