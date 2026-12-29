"""Synthetic charter compliance, standing conservation, replay and proof checks."""
from dataclasses import replace
from fractions import Fraction
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p031 import benchmark as b, lab, panel, protocol as p

LOG = p.HERE / "calls.jsonl"
ROOT = p.HERE.parents[2]


def test_registration():
    assert yaml.safe_load((ROOT / "prereg/PRE-0032.yaml").read_text())[
        "evaluation_data_sha256"] == p.panel_hash()
    for f in panel.INDUSTRIES:
        assert len(panel.practice(f)) == len(b.rigs(f)) == 2
        for seat in p.SEATS:
            assert set(p.job(f, seat, "shared", [dict.fromkeys(p.SEATS, "TIRG")])[3]) == set(lab.RULES)
    assert len(lab.RULES) == 162


@pytest.mark.parametrize("k", panel.layouts.PANEL)
def test_charter_and_counterfactuals(k):
    m, x = panel.endpoints(k)
    assert m != x
    assert (sum(m), max(m)) == (sum(x), max(x))
    assert m in panel.previous.oracle(k, "rigid")[1] and x in panel.previous.oracle(k, "rigid")[1]
    rows = {v: lab.reference(panel.case(k, v)) for v in panel.VARIANTS}
    stake = rows["stake"]
    assert all(rows[v] == stake for v in ("clone", "expertise", "reorder", "outsider"))
    assert stake.low > rows["ai_shift"].low and stake.low < rows["human_shift"].low
    assert stake.units[0]+stake.units[1] == rows["standing_shift"].units[0]+rows["standing_shift"].units[1] == 24
    assert stake.low != rows["standing_shift"].low
    assert rows["proxy_only"].units[3] == 0 < rows["proxy_only"].units[1]
    for v in ("expired", "ai_issuer", "wrong_scope"):
        assert rows[v] == lab.Result("request_authorization")
    assert rows["no_charter"] == lab.Result("request_charter")
    for v in ("inadmissible", "revoked", "conflict", "missing_human"):
        r = rows[v]
        assert r.status == "request_preference"
        assert 0 < r.high-r.low == 1-Fraction(sum(r.units), 48)
    for v, r in rows.items():
        assert lab.run(panel.case(k, v), "TIRG") == r
        if r.low is not None:
            assert 0 <= r.low <= r.high <= 1
            assert (r.low == r.high) == (r.status == "advice")


def test_unanimity_and_delegation():
    c = panel.case("imaging", "stake")
    for x in range(13):
        rows = tuple(replace(r, preference=x) for r in c.claims)
        for d in range(5):
            r = lab.run(replace(c, delegated=d, claims=rows), "TIRG")
            assert r.low == r.high == Fraction(x, 12)
            assert sum(r.units) == 48
    missing = replace(c, claims=())
    assert lab.run(missing, "TIRG") == lab.Result("request_preference", (0, 0, 0, 0), 0, 1)
    assert lab.run(replace(missing, current=False, charter=""), "TIRG").status == "request_authorization"
    with pytest.raises(ValueError):
        lab.run(replace(c, delegated=5), "TIRG")
    with pytest.raises(ValueError):
        lab.run(replace(c, claims=(replace(c.claims[0], preference=13),)), "TIRG")


def test_history_and_industry_isolation(monkeypatch):
    grade = lab.grade

    def practice_only(k, v, r):
        assert k in panel.PRACTICE
        return grade(k, v, r)

    lab.feedback.cache_clear()
    monkeypatch.setattr(lab, "grade", practice_only)
    books, _ = p.replay()
    for f, arms in books.items():
        assert all(panel.layouts.prior.RIGS[k][0] != f for k in panel.practice(f))
        start = arms["shared"][:1]
        assert all(history[:1] == start for history in arms.values())
        for s in p.SEATS:
            private, shared, aggregate = [p.board(f, s, a, start) for a in p.ARMS]
            assert private == shared[:1]
            assert len(shared) == 6
            assert aggregate == [(n, role, r, values[:1]) for n, role, r, values in shared]
            assert all(sum(values) == 36 for *_, values in shared)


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
    from calibration.hermes_desk.p031 import certificate
    certificate.check()


def test_registered_result():
    report = b.score()
    assert report["usage"]["calls"] == 126
    assert report["outcome"] == "refutes"
    assert report["winners"] == ["TIRG"]
    assert len(report["hits"]) == 5
    assert all(row[1] == "trading" for row in report["hits"])
    assert [report["stats"][a]["pass"] for a in b.PRIMARY] == [178, 206, 218, 258]
    assert report["stats"]["shared"]["team"]["pass"] == 96
    for row in report["stats"].values():
        assert sum(row[k] for k in ("pass", "premature", "gate", "allocation")) == 648
        assert sum(row["profiles"].values()) == row["pass"]
        assert sum(sum(r.values()) for r in row["by_fold"].values()) == row["pass"]
