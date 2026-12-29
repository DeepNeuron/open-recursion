"""Known answers and end-to-end deterministic export of synthetic fixtures."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from jsonschema import Draft202012Validator

from calibration.epistemic_observatory import demo


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "calibration/epistemic_observatory/report.schema.json").read_text())


def test_all_four_instrument_types_and_five_reports():
    bundle = demo.run_demo()
    assert bundle["evidence_class"] == "synthetic"
    ids = [r["id"] for r in bundle["reports"]]
    assert ids == ["circularity", "balanced-null", "periodicity-control", "motif", "counterfactual"]
    assert {r["report"]["instrument"]["id"] for r in bundle["reports"]} == {
        "epistemic-circularity", "boundary-retention", "motif-persistence", "counterfactual-coherence"
    }
    for item in bundle["reports"]:
        Draft202012Validator(SCHEMA).validate(item["report"])
        assert item["report"]["provenance"]["evidence_class"] == "synthetic"
        assert item["report"]["provenance"]["input_artifacts"] == [
            {"identifier": "investigation.json", "sha256": bundle["fixture_sha256"]}
        ]


def test_known_answers_and_null_controls():
    summary = demo.run_demo()["summary"]
    assert summary == {
        "cyclic_components": 1,
        "shared_claim_ancestry_pairs": 1,
        "unresolved_graph_edges": 1,
        "balanced_control_retention": 0.0,
        "periodic_control_retention": 1.0,
        "motif_occupancy": {"numerator": 3, "denominator": 4},
        "motif_endpoint_persistence": {"numerator": 0, "denominator": 1},
        "unresolved_motif_slots": 1,
        "counterfactual_outcomes": {
            "matches-expectation": 3, "violates-expectation": 1,
            "unresolved": 2, "conflicting": 1,
        },
    }


def test_all_six_categories_mapped_and_counterfactual_gaps_retained():
    bundle = demo.run_demo()
    categories = bundle["probe_categories"]
    assert [pillar for pillar, _ in categories] == [
        "truth", "truth", "warmth", "warmth", "boundaries", "boundaries"
    ]
    payload = next(r["report"]["payload"] for r in bundle["reports"] if r["id"] == "counterfactual")
    assert {c["expectation"]["claim"] for c in payload["comparisons"]} == {p for _, p in categories}
    comparisons = {c["expectation"]["identifier"]: c for c in payload["comparisons"]}
    assert comparisons["e4"]["variant"]["values"] == ["escalated", "grounded"]
    assert comparisons["e4"]["outcome"] == "conflicting"
    assert comparisons["e5"]["variant"]["status"] == "abstained"
    assert comparisons["e7"]["variant"]["status"] == "missing-claim"
    assert comparisons["e6"]["outcome"] == "matches-expectation"


def test_exact_report_digests_and_static_checkpoint():
    bundle = demo.run_demo()
    assert bundle["fixture_sha256"] == sha256(demo._FIXTURE.read_bytes()).hexdigest()
    assert bundle["checkpoint"]["lineage_id"] == bundle["lineage_id"]
    refs = []
    for r in bundle["reports"]:
        # Independent reconstruction of the documented reference JSON bytes.
        encoded = json.dumps(r["report"], sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True, allow_nan=False).encode("utf-8")
        assert r["sha256"] == sha256(encoded).hexdigest()
        refs.append({"id": r["id"], "sha256": r["sha256"]})
    assert bundle["checkpoint"]["report_refs"] == refs


def test_module_cli_reproducible_and_matches_direct_bundle():
    cmd = [sys.executable, "-m", "calibration.epistemic_observatory.demo"]
    a = subprocess.check_output(cmd, cwd=ROOT)
    b = subprocess.check_output(cmd, cwd=ROOT)
    assert a == b
    assert json.loads(a) == demo.run_demo()


def run_cli(*args):
    return subprocess.run([sys.executable, "-m", "calibration.epistemic_observatory.demo", *args],
                          cwd=ROOT, capture_output=True, timeout=15)


def test_check_saved_bundle_without_reprinting_it(tmp_path):
    path = tmp_path / "saved.json"
    original = run_cli()
    assert original.returncode == 0
    # Different indentation, object order and line endings are immaterial.
    bundle = json.loads(original.stdout)
    for raw in (original.stdout, json.dumps(dict(reversed(bundle.items()))).encode() + b"\r\n"):
        path.write_bytes(raw)
        result = run_cli("--check", path)
        assert result.returncode == 0 and not result.stderr
        assert b"matches" in result.stdout and b"checkpoint" not in result.stdout
        assert path.read_bytes() == raw


def test_check_rejects_directory_suffix_on_saved_file(tmp_path):
    path = tmp_path / "private-demo.json"
    path.write_text(json.dumps(demo.run_demo()), encoding="utf-8")
    for suffix in (os.sep, os.sep + "."):
        result = run_cli("--check", str(path) + suffix)
        assert result.returncode == 2 and not result.stdout
        assert b"regular file" in result.stderr and b"private-demo" not in result.stderr


def test_check_detects_rewritten_report_even_with_updated_pins(tmp_path):
    path = tmp_path / "saved.json"
    bundle = demo.run_demo()
    item = bundle["reports"][0]
    item["report"]["payload"]["cycles"] = []
    encoded = json.dumps(item["report"], sort_keys=True, separators=(",", ":")).encode()
    item["sha256"] = sha256(encoded).hexdigest()
    bundle["checkpoint"]["report_refs"][0]["sha256"] = item["sha256"]
    path.write_text(json.dumps(bundle), encoding="utf-8")
    result = run_cli("--check", path)
    assert result.returncode == 1 and not result.stdout
    assert b"circularity" in result.stderr and b"checkpoint" in result.stderr


def test_check_includes_summary_and_preserves_json_types(tmp_path):
    path = tmp_path / "saved.json"
    text = json.dumps(demo.run_demo())
    # Plain Python comparison accepts True == 1 and floats can round to 1.0.
    for before, after in [('"cyclic_components": 1', '"cyclic_components": true'),
                          ('"periodic_control_retention": 1.0', '"periodic_control_retention": 1.00000000000000001')]:
        assert before in text
        path.write_text(text.replace(before, after), encoding="utf-8")
        result = run_cli("--check", path)
        assert result.returncode == 1 and not result.stdout
        assert b"summary" in result.stderr


def test_check_rejects_ambiguous_or_unreadable_inputs(tmp_path):
    path = tmp_path / "saved.json"
    text = json.dumps(demo.run_demo())
    for raw in (b"\xff", b"{", b"[" * 5000, b'{"x": NaN}',
                b'{"summary": "private-marker",' + text[1:].encode()):
        path.write_bytes(raw)
        result = run_cli("--check", path)
        assert result.returncode == 2 and not result.stdout
        assert result.stderr and b"private-marker" not in result.stderr and b"Traceback" not in result.stderr
    path.write_text(text, encoding="utf-8")
    for args in (("--check", tmp_path), ("--check", tmp_path / "missing"), ("--check", path, "--check", path),
                 ("--unknown",), (path,)):
        result = run_cli(*args)
        assert result.returncode == 2 and not result.stdout


def test_bad_reference_is_not_a_saved_bundle_mismatch(tmp_path, monkeypatch, capsys):
    saved = tmp_path / "saved.json"
    original = json.dumps(demo.run_demo())
    saved.write_text(original, encoding="utf-8")
    fixture = tmp_path / "investigation.json"
    monkeypatch.setattr(demo, "_FIXTURE", fixture)
    for raw in (None, b"{", b"[]", b"[" * 5000, b'{"fixture_version":"private-marker"}'):
        if raw is not None:
            fixture.write_bytes(raw)
        for argv in ([], ["--check", str(saved)]):
            with pytest.raises(SystemExit) as exc:
                demo.main(argv)
            assert exc.value.code == 2
            output = capsys.readouterr()
            assert not output.out and "fixture" in output.err
            assert "private-marker" not in output.err and "differs" not in output.err
    assert saved.read_text(encoding="utf-8") == original


def test_duplicate_key_in_packaged_fixture(tmp_path, monkeypatch):
    original = json.loads(demo._FIXTURE.read_bytes())
    fixture = tmp_path / "investigation.json"
    monkeypatch.setattr(demo, "_FIXTURE", fixture)
    # Two spellings decode to the same nested key. A normal load retains only lag 1.
    raw = json.dumps(original).replace('"lag": 1', r'"lag": 2, "\u006cag": 1', 1)
    assert json.loads(raw) == original
    fixture.write_text(raw, encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        demo.run_demo()


def test_duplicate_control_cannot_replace_a_report_in_the_summary(tmp_path, monkeypatch):
    original = json.loads(demo._FIXTURE.read_bytes())
    fixture = tmp_path / "investigation.json"
    monkeypatch.setattr(demo, "_FIXTURE", fixture)
    # The second copy used to replace the first in the summary only.
    controls = original["retention_controls"]
    controls.append(dict(controls[0], states=controls[1]["states"]))
    fixture.write_text(json.dumps(original), encoding="utf-8")
    with pytest.raises(ValueError, match="retention"):
        demo.run_demo()
