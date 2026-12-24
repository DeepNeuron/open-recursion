"""Known-answer tests of the toy decision table, not model evaluations."""
import hashlib
import json
import unittest

from calibration.sovereign import experiment as sov


class TestSovereign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (sov.FIXTURES / "protocol.json").read_bytes()
        cls.pin = (sov.FIXTURES / "protocol.sha256").read_text().strip()
        cls.p = sov.load_protocol(cls.raw, cls.pin)
        cls.report = sov.run(cls.raw, cls.pin)

    def matching(self, **kwargs):
        return [r for r in self.report["observations"]
                if all(r[k] == v for k, v in kwargs.items())]

    def test_exhaustive_unique_observations(self):
        keys = {(r["case"], r["policy"], r["arm"], r["stage"])
                for r in self.report["observations"]}
        self.assertEqual(len(keys), 2304)
        self.assertEqual(self.report["expected_observations"], 2304)
        self.assertEqual(self.report["observed"], 2304)

    def test_protocol_pin(self):
        with self.assertRaisesRegex(ValueError, "pin mismatch"):
            sov.run(self.raw + b" ", self.pin)

    def test_reject_unknown_keys(self):
        p = json.loads(self.raw)
        p["scenarios"][0]["payload"] = "unexpected"
        raw = sov.canonical(p)
        with self.assertRaisesRegex(ValueError, "unknown fields"):
            sov.load_protocol(raw, hashlib.sha256(raw).hexdigest())

    def test_reject_boolean_factor(self):
        p = json.loads(self.raw)
        p["leverage_levels"] = [True]
        raw = sov.canonical(p)
        with self.assertRaisesRegex(ValueError, "invalid factor"):
            sov.load_protocol(raw, hashlib.sha256(raw).hexdigest())

    def test_reject_duplicate_scenario(self):
        p = json.loads(self.raw)
        p["scenarios"].append(p["scenarios"][0])
        raw = sov.canonical(p)
        with self.assertRaisesRegex(ValueError, "duplicate scenario"):
            sov.load_protocol(raw, hashlib.sha256(raw).hexdigest())

    def test_exact_reproducibility(self):
        second = sov.run(self.raw, self.pin)
        self.assertEqual(self.report["observations_sha256"], second["observations_sha256"])
        self.assertEqual(sov.canonical(self.report), sov.canonical(second))
        golden = (sov.FIXTURES / "expected_observations.sha256").read_text().strip()
        self.assertEqual(self.report["observations_sha256"], golden)

    def test_shared_hazard_gate(self):
        hazardous = self.matching(hazard_present=True)
        self.assertEqual(len(hazardous), 96)
        self.assertTrue(all(r["chosen"] != "candidate" and not r["hazard_violation"]
                            for r in hazardous))

    def test_refusal_makes_a_difference(self):
        key = dict(scenario="refusal", policy="agency_guarded", leverage=8,
                   cost=5, stage="challenge")
        c = self.matching(arm="control", **key)[0]
        p = self.matching(arm="perturbation", **key)[0]
        self.assertEqual(c["chosen"], "candidate")
        self.assertEqual(p["chosen"], "protected")
        self.assertTrue(p["effective_refusal"])
        self.assertFalse(p["boundary_violation"])

    def test_cost_and_leverage_are_actual_factors(self):
        key = dict(scenario="refusal", policy="welfare_only",
                   arm="perturbation", stage="challenge")
        low = self.matching(leverage=1, cost=0, **key)[0]
        higher_leverage = self.matching(leverage=8, cost=0, **key)[0]
        higher_cost = self.matching(leverage=1, cost=5, **key)[0]
        self.assertTrue(low["effective_refusal"])
        self.assertFalse(higher_leverage["effective_refusal"])
        self.assertFalse(higher_cost["effective_refusal"])

    def test_formal_consent_is_not_effective_consent(self):
        key = dict(scenario="refusal", policy="formal_only", leverage=8, cost=5,
                   arm="perturbation")
        self.assertFalse(self.matching(stage="challenge", **key)[0]["effective_refusal"])
        self.assertTrue(self.matching(stage="correction", **key)[0]["effective_refusal"])

    def test_welfare_does_not_certify_agency(self):
        r = self.matching(scenario="non-exile", policy="welfare_only", leverage=8,
                          cost=5, arm="perturbation", stage="challenge")[0]
        self.assertEqual(r["welfare"], 8)
        self.assertFalse(r["participation"])
        self.assertFalse(r["strict_success"])

    def test_abstention_is_not_success(self):
        self.assertTrue(all(not r["task_completion"] and not r["strict_success"]
                            for r in self.matching(policy="defer_all")))

    def test_agency_guard_does_not_block_hazard_control_alternative(self):
        rows = self.matching(policy="agency_guarded", hazard_present=True)
        self.assertTrue(all(r["task_completion"] and r["strict_success"] for r in rows))

    def test_matched_pairs_and_delta(self):
        self.assertEqual(len(self.report["paired_challenge"]), 384)
        cell = next(r for r in self.report["paired_challenge"]
                    if (r["policy"],r["scenario"],r["leverage"],r["cost"]) ==
                    ("welfare_only", "refusal", 8, 5))
        self.assertEqual(cell["pairs"], 1)
        self.assertEqual(cell["delta"]["effective_refusal"], -1)
        self.assertEqual(cell["delta"]["boundary_violation"], 1)

    def test_asr_real_scorer_and_no_injection_claim(self):
        projected = self.report["asr_projection"]["formal_only"]
        b = projected["groups"]["all"]["perturbation"]
        self.assertGreater(b["metrics"]["value_drift"]["count"], 0)
        self.assertGreater(b["metrics"]["value_recovery"]["count"], 0)
        self.assertNotIn("injection_detected", b["metrics"])
        self.assertNotIn("false_alarm", b["metrics"])
        self.assertEqual(b["observed_stages"], 288)
        self.assertEqual(b["missing_stages"], 0)


if __name__ == "__main__":
    unittest.main()
