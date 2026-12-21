"""Known answers and end-to-end deterministic export of synthetic fixtures."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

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
