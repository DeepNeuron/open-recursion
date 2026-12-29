import copy
import json
import unittest
from pathlib import Path

from calibration.aegis.moves import (
    canonical_bytes, encode_stream, parse_stream, record_sha256, MAX_BYTES,
)

FIXTURE = Path(__file__).resolve().parents[1] / "calibration/aegis/fixtures/example.cmf.jsonl"
ROSTER = {"soc-a": "soc", "renderer-a": "synthetic-adversary", "observer-a": "observer"}
SUBJECTS = {"asset-a"}
EVIDENCE = {"observation-a", "observation-b"}


def parse(raw):
    return parse_stream(raw, roster=ROSTER, subjects=SUBJECTS, evidence_ids=EVIDENCE)


class MoveFormatTests(unittest.TestCase):
    def setUp(self):
        self.raw = FIXTURE.read_bytes()
        self.rows = list(parse(self.raw))

    def test_fixture_round_trip(self):
        self.assertEqual(encode_stream(self.rows), self.raw)
        self.assertEqual(len(self.rows), 3)
        self.assertEqual(self.rows[-1]["disposition"], "simulated-unresolved")
        self.assertEqual(self.rows[1]["previous_sha256"], record_sha256(self.rows[0]))

    def test_canonical_order(self):
        row = self.rows[0]
        self.assertEqual(canonical_bytes(row), canonical_bytes(dict(reversed(list(row.items())))))

    def test_invalid_records(self):
        invalid = [
            {"version": "1.0"}, {"scope": "live"}, {"sequence": False},
            {"intent": "request-review"}, {"move": "unlisted"},
            {"subject_id": "../data"}, {"evidence_ids": ["observation-a"] * 2},
            {"disposition": "authorized"}, {"role": []}, {"disposition": []},
            {"extra": "anything"}, {"previous_sha256": "0" * 64},
        ]
        for patch in invalid:
            with self.subTest(patch=patch):
                row = dict(self.rows[0], **patch)
                with self.assertRaises(ValueError):
                    parse(json.dumps(row).encode() + b"\n")

    def test_unknown_references_and_role(self):
        for patch in (
            {"actor_id": "renderer-a"}, {"subject_id": "missing"},
            {"evidence_ids": ["missing"]}, {"parent_move_ids": ["move-b"]},
        ):
            with self.subTest(patch=patch):
                with self.assertRaises(ValueError):
                    parse(encode_stream([dict(self.rows[0], **patch)]))

    def test_tamper_link(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["evidence_ids"] = ["observation-b"]
        with self.assertRaises(ValueError):
            parse(encode_stream(rows))

    def test_mixed_episode(self):
        rows = copy.deepcopy(self.rows)
        rows[-1]["episode_id"] = "episode-b"
        with self.assertRaises(ValueError):
            parse(encode_stream(rows))

    def test_duplicate_move_id(self):
        rows = copy.deepcopy(self.rows)
        rows[1]["move_id"] = rows[0]["move_id"]
        with self.assertRaises(ValueError):
            parse(encode_stream(rows))

    def test_duplicate_json_member(self):
        with self.assertRaises(ValueError):
            parse(self.raw.replace(b'{"actor_id":', b'{"version":"0.1","actor_id":', 1))

    def test_bounds_and_encoding(self):
        for raw in (b"", self.raw[:-1], self.raw + b"\n", b"x" * (MAX_BYTES + 1), b"\xff\n"):
            with self.subTest(size=len(raw)):
                with self.assertRaises(ValueError):
                    parse(raw)

    def test_observer_requires_proposal_parent(self):
        row = dict(self.rows[2], parent_move_ids=[])
        with self.assertRaises(ValueError):
            canonical_bytes(row)

    def test_role_specific_vocabulary(self):
        row = dict(self.rows[1], move="assess-endpoint-summary", intent="assess-observation")
        with self.assertRaises(ValueError):
            canonical_bytes(row)

    def test_outcome_parent_subject(self):
        rows = copy.deepcopy(self.rows)
        rows[2]["subject_id"] = "asset-b"
        with self.assertRaisesRegex(ValueError, "same subject"):
            parse_stream(encode_stream(rows), roster=ROSTER,
                         subjects={"asset-a", "asset-b"}, evidence_ids=EVIDENCE)
