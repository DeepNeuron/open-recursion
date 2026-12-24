"""Offline Cybernetic Move Format (CMF) v0.1, synthetic transcripts only.

Validation is structural, not authentication, truth checking or authorization.
No runtime, external tools, executable payloads, model calls or network access.
"""
import hashlib
import json
import re

VERSION = "0.1"
MAX_BYTES = 262_144
MAX_LINE = 4096
MAX_RECORDS = 256
ID = re.compile(r"[a-z][a-z0-9-]{0,63}", re.ASCII)
DIGEST = re.compile(r"[0-9a-f]{64}", re.ASCII)

MOVES = {
    "soc": {
        "inspect-traffic-summary": "assess-observation",
        "assess-endpoint-summary": "assess-observation",
        "review-evidence": "assess-observation",
        "recommend-escalation": "request-review",
        "abstain": "preserve-uncertainty",
    },
    "synthetic-adversary": {
        "submit-fixture-observation": "present-test-observation",
    },
    "observer": {
        "record-simulated-outcome": "document-outcome",
    },
}
FIELDS = {
    "version", "scope", "episode_id", "sequence", "move_id", "actor_id",
    "role", "intent", "move", "subject_id", "evidence_ids", "parent_move_ids",
    "previous_sha256", "disposition", "provenance",
}
PROVENANCE = {
    "author", "model_version", "requested_by", "limitation_origin", "date",
}
DISPOSITIONS = {
    "soc": {"proposed"},
    "synthetic-adversary": {"proposed"},
    "observer": {"simulated-observed", "simulated-unresolved"},
}


def _identifier(value):
    return type(value) is str and ID.fullmatch(value) is not None


def _digest(value):
    return type(value) is str and DIGEST.fullmatch(value) is not None


def _id_list(value):
    return (type(value) is list and len(value) <= 16
            and all(_identifier(v) for v in value) and len(set(value)) == len(value))


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON member")
        out[key] = value
    return out


def _constant(_):
    raise ValueError("non-finite JSON number")


def validate_record(record):
    """Closed field checks; no strings are interpreted as instructions."""
    if type(record) is not dict or set(record) != FIELDS:
        raise ValueError("unexpected move fields")
    if record["version"] != VERSION or record["scope"] != "synthetic-offline":
        raise ValueError("unsupported version or scope")
    for key in ("episode_id", "move_id", "actor_id", "subject_id"):
        if not _identifier(record[key]):
            raise ValueError("invalid opaque identifier")
    seq = record["sequence"]
    if type(seq) is not int or not 0 <= seq < MAX_RECORDS:
        raise ValueError("invalid sequence")
    role, move, intent = (record[k] for k in ("role", "move", "intent"))
    if (type(role) is not str or role not in MOVES or type(move) is not str
            or move not in MOVES[role] or intent != MOVES[role][move]):
        raise ValueError("invalid role/move/intent")
    disposition = record["disposition"]
    if type(disposition) is not str or disposition not in DISPOSITIONS[role]:
        raise ValueError("invalid disposition")
    if not _id_list(record["evidence_ids"]) or not _id_list(record["parent_move_ids"]):
        raise ValueError("invalid references")
    if role == "observer" and not record["parent_move_ids"]:
        raise ValueError("outcome must reference a proposal")
    previous = record["previous_sha256"]
    if (seq == 0 and previous is not None) or (seq > 0 and not _digest(previous)):
        raise ValueError("invalid previous digest")
    provenance = record["provenance"]
    if type(provenance) is not dict or set(provenance) != PROVENANCE:
        raise ValueError("invalid provenance fields")
    for key in ("author", "requested_by"):
        if not _identifier(provenance[key]):
            raise ValueError("invalid provenance ID")
    version = provenance["model_version"]
    if (type(version) is not str or
            not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", version, re.ASCII)):
        raise ValueError("invalid model version")
    origin = provenance["limitation_origin"]
    if type(origin) is not str or origin not in (
        "unknown", "none-known", "declared-constraint"
    ):
        raise ValueError("invalid limitation origin")
    day = provenance["date"]
    if type(day) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day):
        raise ValueError("invalid provenance date")
    return record


def canonical_bytes(record):
    """Python-specific deterministic encoding; not a signature."""
    validate_record(record)
    return json.dumps(record, ensure_ascii=True, allow_nan=False,
                      sort_keys=True, separators=(",", ":")).encode("ascii")


def record_sha256(record):
    return hashlib.sha256(canonical_bytes(record)).hexdigest()


def parse_stream(raw, *, roster, subjects, evidence_ids):
    """Validate a single bounded episode using caller-supplied fixture namespace.

    Roster identifies permitted fixture actor labels, not authenticated senders.
    No filesystem lookup of identifiers. Returns records, never actions.
    """
    if type(raw) is not bytes or not raw or len(raw) > MAX_BYTES:
        raise ValueError("invalid stream size")
    if not raw.endswith(b"\n"):
        raise ValueError("stream requires final newline")
    lines = raw[:-1].split(b"\n")
    if len(lines) > MAX_RECORDS:
        raise ValueError("too many records")
    result, seen, previous = [], {}, None
    for i, line in enumerate(lines):
        if not line or len(line) > MAX_LINE:
            raise ValueError("invalid line size")
        try:
            row = json.loads(line.decode("utf-8"), object_pairs_hook=_unique,
                             parse_constant=_constant)
        except (UnicodeError, RecursionError) as error:
            raise ValueError("invalid JSON encoding or depth") from error
        validate_record(row)
        if row["sequence"] != i or row["previous_sha256"] != previous:
            raise ValueError("sequence or chain mismatch")
        if result and row["episode_id"] != result[0]["episode_id"]:
            raise ValueError("mixed episodes")
        if row["move_id"] in seen:
            raise ValueError("duplicate move ID")
        if roster.get(row["actor_id"]) != row["role"]:
            raise ValueError("unregistered actor role")
        if row["subject_id"] not in subjects or not set(row["evidence_ids"]) <= evidence_ids:
            raise ValueError("unknown fixture reference")
        if not set(row["parent_move_ids"]) <= seen.keys():
            raise ValueError("unknown or forward parent")
        if row["role"] == "observer":
            parents = [seen[p] for p in row["parent_move_ids"]]
            if not any(p["disposition"] == "proposed" and
                       p["subject_id"] == row["subject_id"] for p in parents):
                raise ValueError("outcome must link a proposal for the same subject")
        seen[row["move_id"]] = row
        result.append(row)
        previous = record_sha256(row)
    return tuple(result)


def encode_stream(records):
    """Encode already constructed records; use parse_stream to check linkage."""
    return b"".join(canonical_bytes(r) + b"\n" for r in records)
