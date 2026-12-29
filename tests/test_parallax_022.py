"""Independent checks of the finite search, binding, transfer and recorded scores."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import shutil

import pytest
import yaml

from calibration.hermes_desk.p022 import benchmark as b, certificate, protocol as p, structures as lab

ROOT = Path(__file__).resolve().parents[1]


def test_registration():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0021.yaml").read_text())
    assert p.panel_hash() == plan["evaluation_data_sha256"]
    b.check()
    assert len(set(lab.PREPARATIONS)) == len(set(lab.PATHS)) == 8


def test_exact_transfer_and_failure():
    for case in lab.UNIQUE:
        code, = lab.solutions(case, "native")
        for order in lab.ORDERS:
            renamed, = lab.solutions(case, order)
            assert lab.physical(renamed, order) == code
            row = b.trial(case, order, renamed)
            assert row["hit"] and row["bits"] == 8 and row["fault_bits"] == 7
        assert lab.measurements(case) != lab.fault(case)
        for missing in ("NONE", "MANY"):
            assert not b.trial(case, "native", missing)["bits"]


def test_controls():
    for order in lab.ORDERS:
        for case in ("fork", "split"):
            assert b.trial(case, order, "MANY")["correct"]
            for code in lab.solutions(case, order):
                row = b.trial(case, order, code)
                assert row["valid"] and not row["correct"]
        for case in ("jam", "clash"):
            assert b.trial(case, order, "NONE")["correct"]
            assert not b.trial(case, order, "MANY")["correct"]


@pytest.mark.parametrize("case", lab.CASES)
def test_all_assignments_against_physical_tables(case):
    mon = case in lab.MONOIDS
    for order in lab.ORDERS:
        spec = lab.instrument(case, order)
        for bits in product("01", repeat=4 if mon else 8):
            code = "".join(bits)
            h = list(map(int, lab.physical(code, order)))
            valid = set(h[:4]) == {0, 1} and h[0] == 0
            if mon:
                op, low, anchors = lab.MONOIDS[case]
                valid &= all(h[x] == y for x, y in anchors)
                valid &= all(h[lab.OPS[op](i, j)] == lab.OPS[low](h[i], h[j])
                             for i, j in product(range(4), repeat=2))
            else:
                valid &= set(h[4:]) == {0, 1}
                for i, edge in product(range(4), range(3)):
                    src, dst = (4, 0) if edge == 2 else (0, 4)
                    fine, low = lab.DIAGRAMS[case][edge], lab.DIAGRAMS[case][edge+3]
                    valid &= h[dst+int(fine[i])] == int(low[h[src+i]])
            assert valid == (lab.witness(spec, code) is None)


def test_forecasts_do_not_certify_naturality():
    # The reduced paths start on L. An incorrect R map can pass all eight.
    row = b.trial("cycle", "native", "01100011")
    assert row["exact"] and not row["hit"] and not row["valid"]
    assert "edge" in lab.witness(lab.instrument("cycle", "native"), "01100011")
    for case in lab.UNIQUE[:3]:
        assert {code for i in range(16) if b.trial(case, "native", code := f"{i:04b}")["exact"]} == set(
            lab.solutions(case, "native"))


def test_intervention_isolation(monkeypatch):
    def forbidden(*_):
        raise AssertionError("Leaked oracle")
    for name in ("solutions", "measurements", "forecast", "fault"):
        monkeypatch.setattr(lab, name, forbidden)
    for case, order in product(lab.CASES, lab.ORDERS):
        draft = "0" * (4 if case in lab.MONOIDS else 8)
        review, witness = [p.job(case, order, "tape", arm, draft) for arm in p.ARMS]
        assert review[1][:3] == witness[1][:3] and review[2] == witness[2]
        assert witness[1][2]["content"] == draft
        assert "constant" in witness[1][-1]["content"]
        assert "constant" not in review[1][-1]["content"]
        assert review[0]["input"] != witness[0]["input"]


def test_certificate_is_bound():
    src = (p.HERE / "Structure.lean").read_text()
    assert src.endswith(certificate.finite())
    assert src.count("theorem classify_") == 20
    assert "sorry" not in src and "native_decide" not in src and "axiom " not in src


def test_reject_invalid():
    for code in ("", "110", "2101", "11111", "NONE"):
        with pytest.raises(ValueError):
            lab.witness(lab.instrument("flags", "native"), code)


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean executable unavailable")
def test_lean():
    certificate.check("lean")


def test_bound_lean_counterexample_and_frozen_log():
    from calibration.hermes_desk.p022.view import build

    report = b.score()
    assert report["usage"]["calls"] == 360
    assert report["outcome"] == "refutes"
    draft, review, feedback = report["arms"].values()
    for seat in ("charts", "scanner"):
        row = draft["rows"]["switch"]["native"][seat]
        assert row["answer"] == "01010101"
        assert row["prediction"] == (0, 1, 0, 1, 1, 0, 1, 0)
        assert row["exact"] and not row["valid"]
    assert [r["total"]["paired"] for r in (draft, review, feedback)] == [1, 0, 0]
    assert [r["total"]["hit"] for r in (draft, review, feedback)] == [12, 5, 4]
    assert [r["total"]["lost"] for r in (review, feedback)] == [7, 8]
    assert [r["total"]["repair"] for r in (review, feedback)] == [0, 0]
    assert [r["total"]["bits"] for r in (draft, review, feedback)] == [310, 164, 142]
    page = build(report)
    assert "/* STARS */" not in page and "/* DATA */" not in page
    data, _ = json.JSONDecoder().raw_decode(page.split("const data=", 1)[1])
    assert len(data["cases"]) == 10
    assert data["cases"]["switch"]["native"]["lookup"]["01010101"][1] == "01011010"


def test_reordered_or_rebound_records_rejected(tmp_path):
    rows = (p.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "tamper.jsonl"
    for invalid in (rows[1:], rows[:-1], rows + ["null"], [rows[0], rows[2], rows[1]] + rows[3:],
                    [json.dumps({**json.loads(rows[0]), "answer": "1111"})] + rows[1:],
                    [json.dumps({**json.loads(rows[0]), "ms": True})] + rows[1:]):
        path.write_text("\n".join(invalid))
        with pytest.raises(ValueError):
            p.replay(path)


def test_artifact_manifest():
    manifest = yaml.safe_load((ROOT / "results/RES-0018.yaml").read_text())
    for item in manifest["reproduction"]["artifacts"]:
        assert sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]
