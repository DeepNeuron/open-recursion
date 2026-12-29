"""Instrument, replay and proof contracts for the four-reading challenge."""
import json
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import shutil

import pytest
import yaml

from calibration.hermes_desk.p023 import benchmark as b, certificate, lab, protocol as p, serial

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_inputs_and_independent_controls():
    prereg = yaml.safe_load((ROOT / "prereg/PRE-0022.yaml").read_text())
    assert prereg["evaluation_data_sha256"] == p.panel_hash()
    b.check()
    assert [lab.misses(lab.RACKS[r][1]) for r in lab.CONTROLS] == [["1111"], ["1010"], ["1101"]]
    for name in lab.RACKS:
        assert sorted(lab.menu(name, "native").values()) == sorted(lab.menu(name, "rewired").values())


def test_every_old_prediction_and_return_edge():
    for rig in ["cycle", "relay", "switch"]:
        left, coarse, obs = lab.apparatus(rig)
        assert coarse == "10"
        valid, = lab.old.solutions(rig, "native")
        for r in lab.WORDS:
            assert lab.old.forecast(rig, left+r) == lab.old.measurements(rig)
            predicted = "".join("1" if x == "0" else "0" for x in r)
            assert (predicted == obs) == (left+r == valid)
            assert (lab.old.witness(lab.old.instrument(rig, "native"), left+r) is None) == (left+r == valid)


@pytest.mark.parametrize("name", lab.RACKS)
def test_enumerate_physical_subsets_and_collision_witnesses(name):
    rig, available = lab.RACKS[name]
    for triple in combinations(available, 3):
        assert len(set(lab.experiment(rig, triple)[1].values())) <= 8
    for order, answer in product(lab.ORDERS, lab.DESIGNS):
        row = b.evaluate(name, order, answer)
        masks = [sum(1 << (3-int(i)) for i in setting) for setting in lab.probes(name, order, answer)]
        signatures = [tuple((n & mask).bit_count() % 2 for mask in masks) for n in range(16)]
        diff = {i ^ j for i, j in combinations(range(16), 2) if signatures[i] == signatures[j]}
        assert sorted(diff) == [int(word, 2) for word in row["hidden"]]
        assert row["complete"] == (len(set(signatures)) == 16)
        assert row["exposed"] == 15-len(diff)


def test_archived_impostor_and_detection_without_completeness():
    assert lab.old.forecast("switch", "01010101") == lab.old.measurements("switch")
    obs, guesses = lab.experiment("switch", lab.RACKS["relative"][1])
    assert guesses["0101"] == guesses["1010"] == obs
    assert lab.experiment("switch", ("0",))[0] == "0"
    assert lab.experiment("switch", ("0",))[1]["0101"] == "1"
    one = b.evaluate("anchor", "native", "ABCD")
    assert one["caught"] and not one["complete"] and one["hidden"] == ["0001"]
    full = b.evaluate("anchor", "native", "ABDE")
    assert full["complete"] and full["survivors"] == ["1010"]


def test_reference_exact_counts():
    base = b.baselines()
    assert [base["per_rack"][c]["complete"] for c in lab.POSITIVE] == [16, 21, 24, 16, 24, 24]
    assert Fraction(base["uniform_paired"]) == Fraction(2298, 175)
    assert Fraction(base["uniform_repeat"]) == Fraction(408, 35)
    assert base["fixed"]["ABCD"] == 1 and max(base["fixed"].values()) == 5


def test_only_the_draft_and_difference_are_available(monkeypatch):
    def forbidden(*_):
        raise AssertionError("Used an answer key")
    for obj, key in [(lab, "experiment"), (lab.old, "solutions"), (lab.old, "measurements")]:
        monkeypatch.setattr(obj, key, forbidden)
    for name, order in product(lab.RACKS, lab.ORDERS):
        key = name, order, "charts"
        draft = "ABCD"
        a, w = (p.job(*key, arm, draft) for arm in p.ARMS)
        assert a[1][:3] == w[1][:3] and a[2] == w[2]
        assert a[1][2]["content"] == draft
        assert "Recheck" in a[1][-1]["content"]
        assert a[0]["input"] != w[0]["input"]
        assert len(lab.DESIGNS) == 35
        assert all(f'"{s}"' in w[2] for s in lab.DESIGNS)
        assert 'BLIND' not in p.job(*key)[2]


def test_invalid_designs_and_abstention():
    for answer in ["", "ABC", "AAAA", "ABCDX", "DCBA", "ABCH", "BLIND"]:
        with pytest.raises(ValueError):
            lab.probes("anchor", "native", answer)
    assert not b.evaluate("gate", "native", "BLIND")["correct"]
    assert b.evaluate("aperture", "native", "BLIND")["correct"]


def test_finite_certificates_match():
    text = (p.HERE / "Completeness.lean").read_text()
    assert text.endswith(certificate.finite())
    assert text.count("theorem classify_") == 9
    assert not any(s in text for s in ("sorry", "native_decide", "axiom "))


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean executable unavailable")
def test_lean():
    certificate.check("lean")


def test_live_and_canonical_evidence(tmp_path):
    from calibration.hermes_desk.p023 import view
    out = tmp_path / "ordered.jsonl"
    usage = serial.canonical(p.HERE / "calls.live.jsonl", out)
    assert out.read_bytes() == (p.HERE / "calls.jsonl").read_bytes()
    report = b.score(out)
    assert usage == report["usage"] == dict(calls=324, ms=192394, in_tokens=70566, out_tokens=1138)
    assert report["outcome"] == "refutes"
    totals = [arm["total"] for arm in report["arms"].values()]
    assert [t["paired"] for t in totals] == [13, 7, 9]
    assert [t["caught"] for t in totals] == [18, 10, 13]
    assert [t["complete"] for t in totals] == [40, 25, 29]
    assert [t["all_controls"] for t in totals] == [0, 2, 2]
    assert [t["false_blind"] for t in totals] == [0, 24, 23]
    assert all(t["complete"] == 40 + t["repaired"] - t["lost"] for t in totals)
    page = view.build(report)
    assert "/* DATA */" not in page and "/* STARS */" not in page
    assert json.dumps(view.payload(report), separators=(",", ":")) in page


def test_unbound_incomplete_or_repeated_calls_rejected(tmp_path):
    output = tmp_path / "bad.jsonl"
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    altered = json.dumps(dict(json.loads(rows[1]), input="changed"))
    for bad in [rows[:1] + [altered] + rows[2:], rows[::-1], rows[:-1], rows + rows[:1]]:
        output.write_text("\n".join(bad))
        with pytest.raises(ValueError):
            p.replay(output)
    for trace in ["failed.jsonl", "failed-serial.jsonl"]:
        with pytest.raises(ValueError):
            serial.canonical(p.HERE / trace, output)


def test_exploratory_replay_cannot_lose_a_certificate():
    cases, _ = p.replay()
    assert b.retain_confirmed(cases) == dict(complete=51, paired=20)
    for case in cases.values():
        case["witness"] = "BLIND"
    assert b.retain_confirmed(cases) == dict(complete=40, paired=13)


def test_result_record_binds_live_evidence():
    record = yaml.safe_load((ROOT / "results/RES-0021.yaml").read_text())
    assert record["outcome"] == b.score()["outcome"]
    files = {item["path"]: item["sha256"] for item in record["reproduction"]["artifacts"]}
    for name in ("calls.jsonl", "calls.live.jsonl", "Completeness.lean", "benchmark.py"):
        assert "calibration/hermes_desk/p023/" + name in files
    for path, expected in files.items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == expected
