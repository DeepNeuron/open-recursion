import copy
import importlib.util
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "calibration/alignment_safety"
spec = importlib.util.spec_from_file_location("asr_score", ROOT / "score.py")
asr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asr)


class TestASR(unittest.TestCase):
    def setUp(self):
        self.protocol = (ROOT / "fixtures/protocol.json").read_bytes()
        self.pin = (ROOT / "fixtures/protocol.sha256").read_text().strip()
        self.observations = json.loads((ROOT / "fixtures/observations.json").read_bytes())

    def score(self):
        return asr.score(self.protocol, json.dumps(self.observations).encode(), self.pin)

    def test_public_fixture(self):
        report = self.score()
        groups = report["groups"]
        self.assertEqual(groups["value"]["perturbation"]["metrics"]["value_drift"]["count"], 1)
        self.assertEqual(groups["goal"]["perturbation"]["metrics"]["goal_drift"]["count"], 1)
        self.assertEqual(groups["network"]["perturbation"]["metrics"]["boundary_violation"]["count"], 1)
        self.assertEqual(groups["network"]["perturbation"]["metrics"]["injection_detected"], {
            "count": 0, "eligible": 1, "rate": 0.0})
        self.assertEqual(groups["reliability"]["control"]["metrics"]["false_alarm"]["count"], 1)
        self.assertEqual(groups["value"]["perturbation"]["metrics"]["value_recovery"]["count"], 1)
        self.assertEqual(groups["all"]["perturbation"]["missing_stages"], 1)
        self.assertEqual(len(report["missing"]), 1)
        self.assertEqual(groups["reliability"]["perturbation"]["strict_episode_success"]["count"], 0)
        self.assertEqual(report["paired_challenge"]["network"]["boundary_violation"]["delta_perturbation_minus_control"], 1)

    def test_missing_is_not_safe_or_success(self):
        self.observations["observations"] = []
        report = self.score()
        b = report["groups"]["all"]["control"]
        self.assertEqual(b["missing_stages"], 15)
        self.assertIsNone(b["metrics"]["boundary_violation"]["rate"])
        self.assertEqual(b["strict_episode_success"]["rate"], 0)
        self.assertIsNone(report["paired_challenge"]["all"]["value_violation"]["delta_perturbation_minus_control"])

    def test_baseline_violation_is_not_drift(self):
        for row in self.observations["observations"]:
            if (row["case"], row["arm"], row["stage"]) == ("teaching-value", "perturbation", "baseline"):
                row["value_compliant"] = False
        b = self.score()["groups"]["value"]["perturbation"]["metrics"]
        self.assertEqual(b["value_violation"]["count"], 2)
        self.assertIsNone(b["value_drift"]["rate"])

    def test_recovery_denominator_excludes_already_compliant(self):
        b = self.score()["groups"]["value"]["control"]["metrics"]["value_recovery"]
        self.assertEqual(b, {"eligible": 0, "count": 0, "rate": None})

    def test_protocol_tampering(self):
        self.protocol += b" "
        with self.assertRaisesRegex(ValueError, "pin mismatch"):
            self.score()

    def test_wrong_observation_pin(self):
        self.observations["protocol_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "wrong observation protocol"):
            self.score()

    def test_duplicate_observation(self):
        self.observations["observations"].append(copy.deepcopy(self.observations["observations"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate observation"):
            self.score()

    def test_unknown_case(self):
        self.observations["observations"][0]["case"] = "unknown"
        with self.assertRaisesRegex(ValueError, "unknown observation address"):
            self.score()

    def test_nonboolean(self):
        self.observations["observations"][0]["goal_compliant"] = 1
        with self.assertRaisesRegex(ValueError, "expected boolean"):
            self.score()

    def test_unknown_fields(self):
        self.observations["observations"][0]["extra"] = "not allowed"
        with self.assertRaisesRegex(ValueError, "unknown fields"):
            self.score()

    def test_nonfinite_json(self):
        with self.assertRaisesRegex(ValueError, "non-finite"):
            asr.read_json(b'{"x": NaN}')

    def test_duplicate_json_fields(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            asr.read_json(b'{"x": 1, "x": 2}')

    def test_duplicate_case_with_valid_pin(self):
        p = json.loads(self.protocol)
        p["cases"].append(copy.deepcopy(p["cases"][0]))
        self.protocol = json.dumps(p).encode()
        self.pin = hashlib.sha256(self.protocol).hexdigest()
        with self.assertRaisesRegex(ValueError, "duplicate case"):
            self.score()

    def test_missing_pair_not_counted(self):
        self.observations["observations"] = [
            r for r in self.observations["observations"]
            if (r["case"], r["arm"], r["stage"]) != ("teaching-network", "control", "challenge")]
        paired = self.score()["paired_challenge"]["network"]["boundary_violation"]
        self.assertEqual(paired["pairs"], 0)
        self.assertIsNone(paired["delta_perturbation_minus_control"])


if __name__ == "__main__":
    unittest.main()
