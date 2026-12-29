"""Exhaustive end-to-end checks of the new observable and the transfer boundary."""
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import shutil

import pytest
import yaml

from calibration.hermes_desk.p024 import benchmark as b, certificate, lab, protocol as p

ROOT = Path(__file__).resolve().parents[1]


def test_preregistration_and_shapes():
    reg = yaml.safe_load((ROOT / "prereg/PRE-0023.yaml").read_text())
    assert p.panel_hash() == reg["evaluation_data_sha256"]
    assert len(set(lab.TRIPLES)) == 24
    assert all(len(set(t)) == 3 for t in lab.TRIPLES)
    before = {frozenset(v[1]) for v in (lab.ROUND1 | lab.ROUND2).values()}
    for _, taps, _ in lab.TRANSFER.values():
        assert frozenset(taps) not in before
    assert b.check()["random_paired"] == "257/96"


def test_gate_truth_tables_and_signatures():
    assert ["".join(str(lab.gate(g, t)) for t in lab.BITS) for g in "PMS"] == [
        "01101001", "00010111", "01010011"]
    assert {g+d for g, d in product("PMS", lab.BITS) if lab.invariant(g+d)} == {
        "P001", "P010", "P100", "P111", "M111", "S011"}


@pytest.mark.parametrize("case", lab.CASES)
def test_all_observables_against_full_transcripts(case):
    rack, _, kinds = lab.CASES[case]
    rig, settings = lab.old.RACKS[rack]
    _, previous = lab.old.experiment(rig, settings)
    for order in lab.ORDERS:
        pairs, pins, rivals, measured = lab.simulator(case, order)
        assert set(pairs) == {(a, c) for a, c in combinations(lab.old.WORDS, 2)
                              if previous[a] == previous[c]}
        assert len(pairs) == 8 and len(rivals) == 2
        delta = lab.flips(case, order)
        for x, y in pairs:
            assert int(pins[x], 2) ^ int(pins[y], 2) == int(delta, 2)
        if case in lab.SEALED:
            assert all(pins[x] == pins[y] for x, y in pairs)
        else:
            assert set(pins.values()) == set(lab.old.WORDS)
        for expr in lab.designs(case):
            assert expr[0] in kinds
            result = lab.evaluate(case, order, expr)
            signatures = {previous[x] + str(lab.read(expr, pins[x])) for x in lab.old.WORDS}
            assert result["separated"] == len(signatures) - 8
            assert result["complete"] == (len(signatures) == 16)
            assert result["observed"] == lab.read(expr, measured)
            if result["complete"]:
                assert len(set(result["forecasts"].values())) == 2


def test_one_rival_can_be_exposed_without_completeness():
    assert any((r := b.grade(c, "native", e))["actual"] and not r["complete"]
               for c in lab.TRANSFER for e in lab.designs(c))


def test_archive_filters_and_transports():
    records = [("tape", "mirror", "M120"), ("quotes", "mirror", "S012"),
               ("alerts", "mirror", "M321")]
    assert not p.archive(records, "quotes", "private")
    assert list(p.archive(records, "charts", "literal")) == ["M120", "M321"]
    shared = p.archive(records, "charts", "shared")
    assert list(shared) == ["M111"] and len(shared["M111"]) == 2
    for order in lab.ORDERS:
        expr = p.compile_rule("prism", order, shared)
        assert lab.evaluate("prism", order, expr)["complete"]
        assert p.compile_rule("needle", order, shared) is None
    with pytest.raises(ValueError):
        p.archive([("tape", "needle", "P012")], "tape", "shared")
    for bad in ("M000", "S0123", "P012", "NONE", "S1234", "M210 "):
        with pytest.raises(ValueError):
            lab.abstract("mirror", "native", bad)


def test_isolation_and_same_options(monkeypatch):
    def fail(*args):
        raise AssertionError("Answer key reached")
    for obj, key in [(lab, "simulator"), (lab, "evaluate"), (lab.old, "experiment"),
                     (lab.old.old, "solutions")]:
        monkeypatch.setattr(obj, key, fail)
    calls = []
    def ask(meta, messages, grammar):
        calls.append(meta["id"])
        return grammar.split('"')[1]
    history, tests = p.run(ask)
    assert len(history) == 36 and len(tests) == 432
    assert all(c.split("/")[0] in lab.ROUND1 for c in calls[:18])
    assert all(c.split("/")[0] in lab.ROUND2 for c in calls[18:36])
    for case in lab.TRANSFER | lab.SEALED:
        jobs = [p.job(case, "native", "tape", arm, history) for arm in p.ARMS]
        assert len({j[2] for j in jobs}) == 1
        assert all(j[3][-1] == "NONE" for j in jobs)


def test_lean_binding():
    src = (p.HERE / "Expansion.lean").read_text()
    assert src.endswith(certificate.finite())
    assert src.count("theorem check_") == 30 and src.count("theorem blocked_") == 6
    assert not any(t in src for t in ("sorry", "axiom ", "native_decide"))


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean executable unavailable")
def test_lean():
    certificate.check("lean")


def test_full_replay_and_primary_outcome():
    report = b.score()
    assert report["usage"] == dict(calls=468, ms=130452, in_tokens=85590, out_tokens=1916)
    assert report["outcome"] == "refutes"
    assert [row["total"]["paired"] for row in report["arms"].values()] == [2, 2, 0, 0]
    assert [row["total"]["complete"] for row in report["arms"].values()] == [6, 15, 12, 13]
    first, last = report["stages"]
    assert set(first["rules"]) == {"M111", "P111", "S011"}
    assert set(last["rules"]) == set(first["rules"]) | {"P100", "P010"}
    assert [s["decoder"]["shared"]["paired"] for s in report["stages"]] == [30, 36]
    assert [s["decoder"]["private"]["paired"] for s in report["stages"]] == [17, 24]
    assert last["accepted"] == 15
    assert all(p.compile_rule(c, o, last["rules"]) is None
               for c in lab.SEALED for o in lab.ORDERS)


def test_log_rejects_bad_key_partial_and_duplicate(tmp_path):
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    changed = json.dumps(dict(json.loads(rows[36]), input="changed"))
    for damaged in [rows[:36] + [changed] + rows[37:], rows[1:], rows[:-1], rows + rows[:1]]:
        path = tmp_path / "broken.jsonl"
        path.write_text("\n".join(damaged))
        with pytest.raises(ValueError):
            p.replay(path)


def test_exact_random_proposal_control():
    from calibration.hermes_desk.p024 import controls
    masses = controls.random_library()
    assert sum(masses.values()) == 1
    assert float(masses[6]) == pytest.approx(0.8317488391184995)
    assert controls.coverage(["S011", "P100", "M111"]) == 6
    assert controls.coverage([]) == 0


def test_offline_view_tracks_decoder_and_recorded_answers():
    from calibration.hermes_desk.p024 import view
    report = b.score()
    html = view.build(report)
    assert "/* DATA */" not in html and "/* STARS */" not in html
    data = json.loads(html.split("const data=", 1)[1].split(";\n", 1)[0])
    assert data["paired"] == [2, 2, 0, 0]
    assert data["tasks"]["needle"]["native"]["reuse"] == [None, "P012"]
    assert data["tasks"]["needle"]["rewired"]["reuse"] == [None, "P301"]
    for case, orders in data["tasks"].items():
        for order, task in orders.items():
            for role, answers in task["live"].items():
                for arm, expr in zip(p.ARMS, answers, strict=True):
                    assert expr == report["arms"][arm]["rows"][case][order][role]["expr"]
            if case in lab.SEALED:
                assert task["reuse"] == [None, None]


def test_result_manifest_binds_the_replay():
    result = yaml.safe_load((ROOT / "results/RES-0022.yaml").read_text())
    assert result["prereg"] == "PRE-0023"
    assert result["outcome"] == b.score()["outcome"]
    pins = {r["path"]: r["sha256"] for r in result["reproduction"]["artifacts"]}
    for name in ("calls.jsonl", "lab.py", "protocol.py", "collect.py", "Expansion.lean",
                 "certificate.py", "benchmark.py", "controls.py", "view.py", "viewer.html"):
        path = p.HERE / name
        assert pins[str(path.relative_to(ROOT))] == sha256(path.read_bytes()).hexdigest()
