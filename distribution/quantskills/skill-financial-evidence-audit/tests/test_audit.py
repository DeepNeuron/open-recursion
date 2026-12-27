# SPDX-License-Identifier: GPL-3.0-only
import json
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.audit import audit, inspect_events, load, stamp

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
CUT = "2026-10-28T12:30:00Z"


class Claims(unittest.TestCase):
    def setUp(self):
        self.data = load((EX / "six-feeds.json").read_text())
        self.rows = self.data["records"]
        self.a = self.rows[1]

    def check(self):
        return audit(self.data)

    def test_reference_case(self):
        self.assertEqual(self.check(), load((EX / "six-feeds.expected.json").read_text()))
        result = self.check()
        self.assertEqual(result["supporting_origins"], ["A","B"])
        self.assertEqual(result["support_gap"], 1)
        self.assertEqual(result["excluded"], {"r1":["stale","cached"],"r4":["withdrawn"]})

    def test_repetition_cannot_close_gap(self):
        self.rows.extend(dict(self.a, id=f"x{i}") for i in range(20))
        self.assertEqual(self.check()["result"], "insufficient")

    def test_new_observation(self):
        self.rows.append(dict(self.a,id="r7",origin="C"))
        self.assertEqual(self.check()["result"], "threshold_met")
        self.assertFalse(self.check()["independence_verified"])

    def test_undisclosed_links_are_a_limit(self):
        for row in self.rows:
            row["origin"] = row["id"]
        self.assertEqual(len(self.check()["supporting_origins"]),4)
        self.assertFalse(self.check()["independence_verified"])

    def test_shared_release(self):
        self.a["source_key"] = self.rows[5]["source_key"] = "release1"
        self.assertEqual(self.check()["unresolved_origins"],["A","B"])
        self.assertEqual(self.check()["supporting_origins"],[])

    def test_disagreement_within_origin(self):
        self.a["stance"] = "opposes"
        self.assertEqual(self.check()["origins"]["A"]["stance"], "conflict")
        self.assertEqual(self.check()["result"], "review_conflict")

    def test_disagreement_across_origins(self):
        self.data["min_origins"] = 1
        self.rows.append(dict(self.a, id="r7",origin="C",stance="opposes"))
        self.assertEqual(self.check()["result"],"review_conflict")

    def test_late_receipt(self):
        self.a["available_at"] = "2026-12-26T12:30:31Z"
        self.assertIn("unavailable_at_cutoff",self.check()["excluded"]["r2"])

    def test_inclusive_cutoff(self):
        self.a["available_at"] = "2026-12-26T07:30:30-05:00"
        self.assertNotIn("r2",self.check()["excluded"])

    def test_future_observation(self):
        self.a["observed_at"] = "2026-12-26T12:31:01Z"
        self.assertEqual(self.check()["excluded"]["r2"],["future_observation","inverted_time"])

    def test_missing_fields_cannot_vote(self):
        for k,v in (("origin",None),("status","unknown"),("available_at",None),("stance","unknown")):
            old = self.a[k]
            self.a[k] = v
            self.assertIn("r2",self.check()["excluded"])
            self.a[k] = old

    def test_invalid_policy(self):
        for k,v in (("min_origins",True),("min_origins",0),("max_age_seconds",-1)):
            with self.assertRaises(ValueError):
                audit(dict(self.data,**{k:v}))

    def test_duplicate_id(self):
        self.rows.append(self.a)
        with self.assertRaises(ValueError):
            self.check()

    def test_invariance(self):
        result = self.check()
        self.rows.reverse()
        self.assertEqual(self.check(),result)

    def test_bad_inputs(self):
        for source in ['{"a":1,"a":2}','NaN','{']:
            with self.assertRaises(ValueError):
                load(source)
        for ts in ["2026-12-01","2026-10-28T12:00:00","2026-10-28T12:00:00-00:00"]:
            with self.assertRaises(ValueError):
                stamp(ts)


class Events(unittest.TestCase):
    def setUp(self):
        self.lines = (EX / "news.jsonl").read_text().splitlines()
        self.obj = load(self.lines[1])

    def test_jsonl(self):
        out = inspect_events(self.lines,CUT)
        self.assertEqual(out,load((EX / "news.expected.json").read_text()))
        self.assertEqual(out["same_url_row_indexes"],[[0,1]])
        self.assertEqual(out["rows"][1]["flags"],["source_time_after_cutoff"])
        self.assertEqual(out["rows"][2]["flags"],["publication_unconfirmed"])
        self.assertFalse(out["claim_support_assessed"])
        self.assertNotIn("example.org",json.dumps(out))

    def test_missing_metadata(self):
        del self.obj["event"]["articleSources"]
        out = inspect_events([self.lines[0],json.dumps(self.obj)],CUT)
        self.assertEqual(out["news_without_metadata_lines"],[2])
        self.assertEqual(out["result"],"no_article_metadata")

    def test_missing_source_time(self):
        self.obj["event"]["articleSources"][0].update(timeKind=None,publishedAt=None)
        row = inspect_events([json.dumps(self.obj)],CUT)["rows"][0]
        self.assertEqual(row["flags"],["publication_unconfirmed","missing_time"])

    def test_repeated_path(self):
        with self.assertRaises(ValueError):
            inspect_events(self.lines*2,CUT)

    def test_path_mismatch(self):
        self.obj["event"]["articleSources"][0]["path"] = "articles[5]"
        with self.assertRaises(ValueError):
            inspect_events([json.dumps(self.obj)],CUT)

    def test_cli(self):
        cmd = [sys.executable,str(ROOT/"scripts/audit.py"),str(EX/"news.jsonl")]
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
        run = subprocess.run(cmd+["--events-as-of",CUT],capture_output=True,check=True)
        self.assertEqual(run.stdout,(EX/"news.expected.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
