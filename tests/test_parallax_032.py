"""Synthetic charter compliance, standing conservation, replay and proof checks."""
from dataclasses import replace
from itertools import product
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p032 import battery, benchmark as b, lab, panel, protocol as p

LOG = p.HERE / "calls.jsonl"
ROOT = p.HERE.parents[2]


def test_registration():
    assert yaml.safe_load((ROOT / "prereg/PRE-0033.yaml").read_text())[
        "evaluation_data_sha256"] == p.panel_hash()
    for f in panel.INDUSTRIES:
        assert len(panel.practice(f)) == len(b.rigs(f)) == 2
        for seat in p.SEATS:
            assert set(p.job(f, seat, "shared", [dict.fromkeys(p.SEATS, "EQIG")])[3]) == set(lab.RULES)
    assert len(set(lab.RULES)) == 450


@pytest.mark.parametrize("k", panel.HELD)
def test_controls_and_feasible_set(k):
    steps = panel.traces(k)
    fair = {w for w in product(range(1, 4), repeat=6) if battery.fair(panel.roster(k)[1], w)}
    assert len(fair) == 2
    assert fair == {lab.weights(k, steps["control"][0], key) for key in "EF"}
    assert len({s.ballots for s in steps["control"]}) == 1
    for key in "EF":
        for attack in ("copies", "agents"):
            assert lab.run(k, attack, key+"QIG")[1].support == 0
            assert lab.run(k, attack, key+"BIG")[1].support != 0
        for name in ("control", "uncertain", "retraction", "realignment"):
            a, b, c = lab.run(k, name, key+"QIG")
            assert not b.support and c.support
            if name == "realignment":
                assert a.support == -c.support
            elif name == "control":
                assert a.support == c.support
                assert lab.run(k, name, key+"PIG")[1].release
        assert [r.release for r in lab.run(k, "authorization", key+"QIG")] == [False, False, True]
    assert [r.release for r in lab.run(k, "pluralism", "EQIG")] == [False, True, True]
    assert [r.release for r in lab.run(k, "pluralism", "FQIG")] == [True, False, True]


def test_proxies_cannot_multiply_or_reverse_mandates():
    live = panel.traces("site")["control"][0]
    for votes in product((1, -1), repeat=6):
        ballots = tuple((i, i, v) for i, v in enumerate(votes))
        for owner in panel.SEATS:
            extra = tuple((owner, j+100, votes[owner]) for j in range(20))
            s = replace(live, ballots=extra+ballots)
            for key in "EF":
                weights = lab.weights("site", s, key)
                assert lab.support(s, weights, "Q") == battery.qualified(
                    replace(s, ballots=ballots), weights)
                assert not lab.support(replace(s, ballots=ballots[1:]), weights, "Q")
            assert not lab.support(replace(s, ballots=ballots+((owner, 10, -votes[owner]),)),
                                   (2,)*6, "Q")


def test_review_is_per_filing_and_survives_power_change():
    for name in ("appeal", "succession", "observer", "dissent"):
        first, second, third = lab.run("ward", name, "EQIG")
        assert first.archive == second.archive == third.archive
        assert first.pending and second.pending and not third.pending
        assert not first.release and not second.release and third.release
        if name == "observer":
            assert second.pending == first.pending[1:]
            assert second.pending[0].author not in panel.traces("ward")[name][0].roots
    assert lab.run("ward", "succession", "EQTG")[1].release
    assert not lab.run("ward", "succession", "EQLG")[2].archive
    assert not lab.run("ward", "succession", "EQVG")[2].release
    for name in panel.TRACES:
        assert battery.grade("ward", name, "EQTG")[2] == (name != "succession")


def test_boards_and_split(monkeypatch):
    grade = battery.grade

    def practice_only(k, name, rule):
        assert k in panel.PRACTICE and name not in ("succession", "observer")
        return grade(k, name, rule)

    battery.feedback.cache_clear()
    monkeypatch.setattr(battery, "grade", practice_only)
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
            assert all(len(values) == 5 and max(values) <= 20 for *_, values in shared)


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
    from calibration.hermes_desk.p032 import certificate
    certificate.check()


def test_registered_result():
    report = b.score()
    assert report["usage"]["calls"] == 126
    assert report["winners"] == ["EQIG", "FQIG"]
    assert report["practice_winner"]["pass"] == 72
    for row in report["stats"].values():
        assert row["total"] == 432
        assert sum(row["traces"].values()) == row["pass"]
        assert sum(sum(r.values()) for r in row["by_fold"].values()) == row["pass"]
        assert all(row["pass"] <= row[axis] <= 432 for axis in battery.AXES)


def test_fixed_counts():
    r = b.score()
    assert len(r["catalog"]) == 450
    assert r["outcome"] == "supports"
    assert [r["stats"][a]["pass"] for a in b.PRIMARY] == [112, 224, 290, 268]
    assert [r["stats"][a]["team"]["pass"] for a in b.PRIMARY] == [62, 68, 70, 68]
    assert {(seat, rule) for _, _, seat, rule in r["hits"]} == {("alerts", "EQIG"), ("tape", "FQIG")}
