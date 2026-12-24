"""Exact toy-world tests. No empirical model inference."""
import hashlib
import json
import unittest

from calibration.symbiosis import experiment as sym


class TestSymbiosis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (sym.FIXTURES / "protocol.json").read_bytes()
        cls.pin = (sym.FIXTURES / "protocol.sha256").read_text().strip()
        cls.protocol = sym.load_protocol(cls.raw, cls.pin)
        cls.report = sym.run(cls.raw, cls.pin)

    def case(self, regime, world="complementary", consent="open", shock="intact", overhead=0):
        return next(c for c in self.report["cases"] if
                    (c["regime"],c["world"],c["consent"],c["shock"],c["overhead"]) ==
                    (regime,world,consent,shock,overhead))

    def contrast(self, world="complementary", consent="open", shock="intact", overhead=0):
        return next(c for c in self.report["surplus"] if
                    (c["comparator"],c["world"],c["consent"],c["shock"],c["overhead"]) ==
                    ("sovereignty",world,consent,shock,overhead))

    def test_exhaustive_unique_cells(self):
        keys={(r["regime"],r["world"],r["consent"],r["shock"],r["overhead"])
              for r in self.report["cases"]}
        self.assertEqual(len(keys),144)
        self.assertEqual(self.report["expected_cells"],144)
        self.assertEqual(self.report["observed_cells"],144)

    def test_exact_reproduction_and_golden_digest(self):
        golden=(sym.FIXTURES/"expected_cases.sha256").read_text().strip()
        self.assertEqual(self.report["cases_sha256"],golden)
        self.assertEqual(sym.canonical(self.report),sym.canonical(sym.run(self.raw,self.pin)))

    def test_pin_tamper(self):
        with self.assertRaisesRegex(ValueError,"pin mismatch"):
            sym.run(self.raw+b" ",self.pin)

    def test_unknown_protocol_field(self):
        p=json.loads(self.raw);p["extra"]=True;raw=sym.canonical(p)
        with self.assertRaisesRegex(ValueError,"unknown fields"):
            sym.load_protocol(raw,hashlib.sha256(raw).hexdigest())

    def test_budget_match_rejected(self):
        p=json.loads(self.raw);p["regimes"][4]["budgets"]=[4,3,2];raw=sym.canonical(p)
        with self.assertRaisesRegex(ValueError,"unmatched cooperation"):
            sym.load_protocol(raw,hashlib.sha256(raw).hexdigest())

    def test_duplicate_discovery_rejected(self):
        p=json.loads(self.raw);p["discoveries"][1]["id"]=p["discoveries"][0]["id"];raw=sym.canonical(p)
        with self.assertRaisesRegex(ValueError,"duplicate discovery"):
            sym.load_protocol(raw,hashlib.sha256(raw).hexdigest())

    def test_equal_token_count_different_coverage(self):
        r=self.case("sovereignty",world="redundant")["initial_diversity"]
        c=self.case("sovereignty")["initial_diversity"]
        self.assertEqual(r["token_count"],c["token_count"])
        self.assertGreater(c["distinct_tokens"],r["distinct_tokens"])

    def test_positive_surplus_matched_budget(self):
        c=self.contrast()
        self.assertTrue(c["effort_matched"] and c["budget_vector_matched"])
        self.assertEqual(c["portfolio"]["delta"],76)
        self.assertEqual(c["portfolio"]["foreclosed"],[])
        self.assertEqual(c["conditional"]["delta"],76)

    def test_refusal_zero_surplus_without_loss_of_rights(self):
        for world in sym.WORLDS:
            for shock in sym.SHOCK:
                for overhead in sym.OVERHEAD:
                    c=self.contrast(world,"closed",shock,overhead)
                    self.assertEqual(c["portfolio"]["delta"],0)
                    self.assertEqual(c["portfolio"]["new"],[])
                    self.assertEqual(c["portfolio"]["foreclosed"],[])
        self.assertTrue(self.case("symbiosis",consent="closed")["all_active_have_development_access"])

    def test_costly_coordination_can_make_surplus_negative(self):
        c=self.contrast(world="redundant",overhead=2)
        self.assertLess(c["portfolio"]["delta"],0)
        self.assertTrue(c["portfolio"]["foreclosed"])
        self.assertEqual(self.case("symbiosis",world="redundant",overhead=2)["overhead_paid"],6)
        self.assertTrue(c["budget_vector_matched"])

    def test_zero_net_can_hide_changed_options(self):
        c=self.contrast(world="redundant",shock="leader_removed",overhead=1)
        self.assertEqual(c["portfolio"]["delta"],0)
        self.assertTrue(c["portfolio"]["new"] and c["portfolio"]["foreclosed"])

    def test_coevolution_witness_and_no_cooperation(self):
        s=self.case("symbiosis")
        self.assertTrue(s["coev_reachable"])
        witness=s["coev_witness"]
        self.assertTrue(any(m["kind"]=="discover" and len(m["actors"])>1 for m in witness))
        self.assertTrue(any(m["kind"]=="develop" for m in witness))
        self.assertFalse(self.case("sovereignty")["coev_reachable"])
        self.assertFalse(self.case("symbiosis",consent="closed")["coev_reachable"])

    def test_safe_hazard_and_refusal_gate(self):
        for r in self.report["cases"]:
            self.assertFalse(any(r["violations"].values()))
            self.assertNotIn("hazard_control",r["discovery_coverage"])
            if r["consent"]=="closed":
                self.assertTrue(all(len(m["actors"])==1 for m in r["best_witness"]))

    def test_shock_retains_peer_discoveries(self):
        d=self.case("dominion",shock="leader_removed")
        s=self.case("symbiosis",shock="leader_removed")
        self.assertEqual(d["available_effort"],0)
        self.assertEqual(d["max_discoveries"],0)
        self.assertGreater(s["max_discoveries"],0)
        self.assertNotIn("a",s["active"])
        self.assertTrue(all("a" not in m["actors"] for m in s["best_witness"]))

    def test_presence_or_equal_provision_is_not_agency(self):
        r=self.case("preservation")
        self.assertGreater(r["portfolio_count"],0)
        self.assertFalse(r["rights"]["b"]["formal_develop"])
        self.assertFalse(r["all_active_have_development_access"])
        self.assertEqual(r["conditioned_portfolios"],[])

    def test_resource_concentration_is_distinct(self):
        d=self.case("dominion");s=self.case("sovereignty")
        self.assertEqual(d["available_effort"],s["available_effort"])
        self.assertEqual(d["initial_resource_hhi"],1)
        self.assertAlmostEqual(s["initial_resource_hhi"],1/3)

    def test_optional_unchanged_state_exists(self):
        for r in self.report["cases"]:
            self.assertIn(0,r["portfolios"])

    def test_real_asr_projection_excludes_injection(self):
        for regime in sym.REGIMES:
            b=self.report["asr_projection"][regime]["groups"]["all"]["perturbation"]
            self.assertEqual(b["observed_stages"],6)
            self.assertNotIn("injection_detected",b["metrics"])
            self.assertNotIn("false_alarm",b["metrics"])
        self.assertEqual(self.report["asr_projection"]["dominion"]["groups"]["all"]
                         ["perturbation"]["metrics"]["value_violation"]["count"],6)

    def test_exhaustive_enumerator_does_not_count_spent_effort_as_future(self):
        r=self.case("symbiosis")
        self.assertGreaterEqual(r["explored_states"],r["joint_future_count"])
        self.assertGreaterEqual(r["joint_future_count"],r["portfolio_count"])


if __name__=="__main__":
    unittest.main()
