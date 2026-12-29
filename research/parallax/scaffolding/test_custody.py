"""Public rehearsal only. All cases, roles and outputs are fictitious."""
from collections import Counter
import copy
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import custody as c
import gate


def rehearsal():
    config = dict(mode="rehearsal", sampling="public synthetic fixtures only",
                  roles={r: "fake-" + r for r in c.ROLES}, cli="mock-cli", model="mock",
                  backend="offline", decoding="none", price="zero", context_tokens=32768,
                  budget_micro_usd=6400)
    rows = []
    for domain, status, origin in itertools.product(gate.DOMAINS, ("clean", "flawed"),
                                                     ("real", "constructed")):
        for _ in range(100):
            i = str(len(rows))
            plan = dict(id=i, cluster="source-" + i, domain=domain, status=status, origin=origin)
            packet = dict(claims={"x": "Claim " + i}, evidence="Synthetic observation " + i,
                          rates=None, trail=None)
            rows.append(dict(plan=plan, packet=packet, key={"x": "private-key-" + i}))
    return dict(config=config, cases=rows)


def responses(jobs):
    return [dict(token=j["token"], session="fake-" + str(i), prompt_sha256=j["prompt_sha256"],
                 cli="mock-cli", model="mock", backend="offline", state="returned",
                 answer="synthetic response " + str(i), ms=20, cost_micro_usd=1,
                 input_tokens=4096, output_tokens=10, operator_ms=3)
            for i, j in enumerate(jobs)]


def grades(packets):
    return [dict(tag=p["tag"], rater1="error", rater2="error", resolution="error", reason="")
            for p in packets]


class Handoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = rehearsal()
        cls.seed = "ab" * 32
        lock, cls.jobs, cls.mapping = c.build(cls.bundle, cls.seed)
        cls.anchor = c.digest(lock)
        cls.raw = responses(cls.jobs)
        cls.packets, cls.links = c.blinds(cls.bundle, cls.seed, cls.mapping, cls.raw)

    def test_registered_cutoffs(self):
        plan = [case["plan"] for case in self.bundle["cases"]]
        for b, c_count, primary, candidate in [
            (1401, 1481, True, True), (1402, 1481, False, False),
            (1401, 1482, True, False), (1440, 1440, False, False)
        ]:
            successes = dict(A=1401, B=b, C=c_count, D=1600)
            rows = [dict(id=str(i), arm=a, state="adjudicated",
                         success=i < successes[a], adverse=False)
                    for i in range(1600) for a in gate.ARMS]
            result = gate.score(plan, rows)
            self.assertEqual(result["primary_numeric_screen"] == "meaningful_superiority", primary)
            self.assertEqual(result["candidate_numeric_screen"], candidate)

    def test_schedule(self):
        plan = [row["plan"] for row in self.bundle["cases"]]
        counts = Counter()
        for pos, (i, a, _) in enumerate(c.schedule(plan, self.seed)):
            cell = tuple(plan[int(i)][k] for k in ("domain", "status", "origin"))
            counts[cell, a, pos % 4] += 1
        self.assertEqual(len(counts), 16 * 4 * 4)
        self.assertEqual(set(counts.values()), {25})
        self.assertEqual(len(self.mapping), 6400)
        self.assertEqual(len(set(self.mapping.values())), 6400)

    def test_formatting(self):
        self.assertEqual(c.review_text('{ "z":1, "a":2 }'), '{"a":2,"z":1}')
        ambiguous = '{"a":1,"a":2}'
        self.assertEqual(c.review_text(ambiguous), ambiguous)

    def test_blinding(self):
        for job in self.jobs:
            self.assertEqual(set(job), {"token", "prompt", "prompt_sha256"})
            self.assertNotIn("private-key-", job["prompt"])
        for p in self.packets:
            self.assertEqual(set(p), {"tag", "packet", "key", "answer"})
            self.assertNotIn(p["tag"], self.mapping)
        self.assertEqual(len(self.links), 6400)

    def test_real_helpers_equal_evidence(self):
        packet = copy.deepcopy(self.bundle["cases"][0]["packet"])
        packet["rates"] = gate.load(c.ROOT / "skills/claim-audit/examples/rates.json")
        packet["trail"] = gate.load(c.ROOT / "skills/independent-review/examples/shared-run.json")
        prompts, transcript = c.render(packet, c.pinned())
        self.assertEqual(transcript["rates"][0]["arithmetic"], "mismatch")
        self.assertTrue(transcript["overlap"]["repeated_references"])
        for a in gate.ARMS:
            self.assertIn(c.encode(packet), prompts[a])
            self.assertEqual(c.encode(transcript) in prompts[a], a == "D")
            self.assertEqual("# Claim audit" in prompts[a], a in ("C", "D"))

    def test_custody(self):
        for key in ("key", "packet", "plan"):
            modified = copy.deepcopy(self.bundle)
            obj = modified["cases"][0][key]
            obj[{"key": "x", "packet": "evidence", "plan": "cluster"}[key]] = "substituted"
            with self.assertRaisesRegex(ValueError, "lock mismatch"):
                c.check_raw(modified, self.seed, self.anchor, self.raw)

    def test_role_collision_and_duplicates(self):
        b = copy.deepcopy(self.bundle)
        b["config"]["roles"]["rater1"] = " FAKE-CURATOR "
        with self.assertRaises(ValueError):
            c.build(b, self.seed)
        b = copy.deepcopy(self.bundle)
        b["cases"][1]["packet"] = b["cases"][0]["packet"]
        with self.assertRaises(ValueError):
            c.build(b, self.seed)

    def test_runtime(self):
        for patch in (dict(model="changed"), dict(token=self.raw[2]["token"]),
                      dict(session=self.raw[2]["session"]), dict(prompt_sha256="wrong"),
                      dict(cost_micro_usd=2), dict(ms=120001), dict(output_tokens=2049),
                      dict(answer=""), dict(state="unaccounted")):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                c.check_raw(self.bundle, self.seed, self.anchor, [dict(self.raw[0], **patch), *self.raw[1:]])

    def test_reject_unresolved_and_overrides(self):
        for patch in (dict(rater1="adverse"), dict(resolution="success"), dict(tag="foreign"),
                      dict(tag=self.packets[1]["tag"])):
            ratings = grades(self.packets)
            ratings[0].update(patch)
            with self.assertRaises(ValueError):
                c.evaluate(self.bundle, self.mapping, self.raw, self.links, ratings)

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)

            def run(action, *args, ok=True):
                p = subprocess.run([sys.executable, str(c.HERE / "custody.py"), action, d, *args],
                                   text=True, capture_output=True)
                self.assertEqual(p.returncode == 0, ok, p.stderr)
                return p.stdout.strip() if ok else p.stderr

            c.save(folder / "private.json", self.bundle)
            anchor = run("freeze")
            raw = responses(gate.load(folder / "jobs.json"))
            raw[0].update(state="timeout", ms=120000, answer="")
            c.save(folder / "raw.json", raw)
            seal = run("commit", "--lock", anchor)
            args = ("--lock", anchor, "--raw", seal)
            changed = dict(raw[1], answer="replacement")
            (folder / "raw.json").write_text(c.encode([raw[0], changed, *raw[2:]]))
            self.assertIn("raw digest mismatch", run("blind", *args, ok=False))
            (folder / "raw.json").write_text(c.encode(raw))
            run("blind", *args)
            ratings = grades(gate.load(folder / "blind.json"))
            self.assertEqual(len(ratings), 6399)
            ratings[0].update(rater2="adverse", reason="synthetic third review")
            for role in ("rater1", "rater2"):
                c.save(folder / (role + ".json"), [
                    dict(tag=r["tag"], vote=r[role], reason="synthetic rating") for r in ratings])
            c.save(folder / "adjudicator.json", [
                dict(tag=ratings[0]["tag"], vote="error", reason="synthetic third review")])
            run("score", *args)
            report = gate.load(folder / "report.json")
            self.assertEqual(report["disagreements"], 1)
            self.assertEqual(report["mode"], "rehearsal")
            self.assertEqual(len(report["rows"]), 6400)
            self.assertEqual(sum(x["adverse"] for x in report["rows"]), 1)
            self.assertFalse(report["numerical"]["release_authorized"])


if __name__ == "__main__":
    unittest.main()
