"""Cross-check partitions, stopping, prices, role isolation and kernel certificates."""
from itertools import combinations
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p033 import benchmark as b, lab, panel, protocol as p

LOG = p.HERE / "calls.jsonl"


def test_registration():
    record = p.HERE.parents[2] / "prereg/PRE-0034.yaml"
    assert yaml.safe_load(record.read_text())["evaluation_data_sha256"] == p.panel_hash()
    assert len(set(panel.PLANS)) == 25
    assert len(set(panel.PANEL)) == 18


def oracle(m):
    # Rebuild the indistinguishability graph directly from controller IDs.
    def signal(i, a):
        x, y = m.tests[a]
        return m.worlds[i][int(x)-1] == m.worlds[i][int(y)-1]

    edges = {(i, j) for i, j in combinations(lab.ALL, 2)
             if (len(set(m.worlds[i])) >= 3) != (len(set(m.worlds[j])) >= 3)
             and all(signal(i, a) == signal(j, a) for a in range(3))}
    ambiguous = {i for edge in edges for i in edge}
    labels = tuple("?" if i in ambiguous else "YX"[len(set(m.worlds[i])) < 3] for i in lab.ALL)

    def search(state, left):
        if len({labels[i] for i in state}) <= 1:
            return 0
        return min(len(state)*m.prices[a] +
                   sum(search({i for i in state if signal(i, a) == bit}, left-{a})
                       for bit in (True, False)) for a in left)
    return labels, search(set(lab.ALL), set(range(3)))


@pytest.mark.parametrize("m", panel.PANEL, ids=lambda m: m.domain+"-"+m.case)
def test_all_programs(m):
    goals, minimum = oracle(m)
    assert goals == lab.targets(m)
    r = b.controls(m)
    assert r["minimum"] == minimum
    assert minimum <= r["fixed"] <= r["cheap"]
    assert minimum <= r["bundle"]
    for plan in panel.PLANS:
        result = lab.evaluate(m, plan)
        assert result["resolved"] == (plan != "N" or m.case == "blind")
        for i, path in enumerate(result["paths"]):
            assert len(set(path.checks)) == len(path.checks) <= 3
            assert path.cost == sum(m.prices[panel.TESTS.index(x)] for x in path.checks)
            assert path.answer == ("?" if plan == "N" else goals[i])
            for j in lab.ALL:
                if m.signals[i] == m.signals[j]:
                    assert result["paths"][j] == path
        if result["resolved"]:
            assert result["paid"] >= minimum
        assert (plan in r["winners"]) == (plan[0] == r["coverage"] and result["paid"] == minimum)
    if m.case == "branch":
        assert (minimum, r["fixed"], r["bundle"]) == (18, 23, 28)
    elif m.case == "direct":
        assert minimum == 12 < r["cheap"] == 17
    elif m.case == "chain":
        assert max(len(x.checks) for x in lab.evaluate(m, r["winners"][0])["paths"]) == 3
    elif m.case == "blind":
        assert minimum == 0 and r["winners"] == ["N"]
    elif m.case == "partial":
        assert goals.count("?") == 2 and minimum > 0


@pytest.mark.parametrize("domain", panel.DOMAINS)
def test_price_flip(domain):
    x, y = [panel.menu(domain, c) for c in ("branch", "reprice")]
    assert (x.worlds, x.signals, x.tests, x.labels) == (y.worlds, y.signals, y.tests, y.labels)
    a, b2 = (b.controls(m)["winners"] for m in (x, y))
    assert {k[1] for k in a}.isdisjoint(k[1] for k in b2)


def test_feedback_isolation():
    m = panel.PANEL[0]
    opened = dict.fromkeys(p.SEATS, "FABB")
    changed = dict(opened, charts="N")
    for stage in p.STAGES:
        a, c = [p.job(m, "quotes", stage, d) for d in (opened, changed)]
        assert (a == c) == (stage != "shared")
        assert m.case not in a[1][1]["content"]
        assert all(w not in a[1][1]["content"] for w in m.worlds)
        assert a[2] == c[2]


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


@pytest.mark.skipif(not shutil.which("lean"), reason="Requires Lean 4.19.0")
def test_lean():
    from calibration.hermes_desk.p033 import certificate
    certificate.check()


def test_registered_result():
    report = b.score()
    assert report["usage"]["calls"] == 324
    for r in report["stats"].values():
        assert r["exact"] <= min(r["classified"], r["optimal_cost"])
        assert r["resolved"] + r["false_blanket"] == 108
        for key in ("domain", "role", "case"):
            assert sum(r[key].values()) == r["exact"]
    assert report["outcome"] == "refutes"
    assert [report["stats"][a]["exact"] for a in p.STAGES] == [13, 13, 13]
    assert [report["stats"][a]["paired"] for a in p.STAGES] == [0, 0, 0]
    assert [report["stats"][a]["false_blanket"] for a in p.STAGES] == [19, 19, 17]
    assert report["books"]["opening"] == report["books"]["private"]
    assert sum(x[s] != y[s] for x, y in zip(report["books"]["opening"], report["books"]["shared"])
               for s in p.SEATS) == 2
