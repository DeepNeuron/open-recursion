import unittest

from calibration.consequence_discovery.jobs import Job, example, trace_jobs


class ConsequenceJobs(unittest.TestCase):
    def test_find_reader_with_no_upstream_reference(self):
        initial, updated = example()
        self.assertEqual(initial.verdict, "unresolved")
        self.assertEqual(updated.verdict, "regression")
        self.assertEqual(updated.witnesses, (("export", "archive", "monthly import"),))
        # One new reader does not close the inventory.
        self.assertEqual(updated.open_links, ("archive",))

    def test_exact_artifact_identity_and_external_closure(self):
        jobs = {"source": Job(None, "v2/report", True, True),
                "old": Job("v1/report", None, True, False),
                "new": Job("v2/report", None, True, True)}
        self.assertEqual(trace_jobs("source", jobs, frozenset()).verdict, "unresolved")
        closed = frozenset({"v2/report"})
        self.assertEqual(trace_jobs("source", jobs, closed).verdict, "excluded")
        jobs["another"] = Job("v2/report", None, True, False)
        self.assertEqual(trace_jobs("source", jobs, closed).witnesses, (("source", "another"),))

    def test_reject_ambiguous_or_unknown_outputs(self):
        job = Job(None, "x")
        with self.assertRaises(ValueError):
            trace_jobs("source", {"source": job, "second": job}, frozenset())
        with self.assertRaises(ValueError):
            trace_jobs("source", {"source": job}, frozenset({"y"}))
        with self.assertRaises(TypeError):
            trace_jobs("source", {"source": job}, "x")
