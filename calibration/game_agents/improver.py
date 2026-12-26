"""Store an untrusted proposal as inert data. No installer or execution hook."""
import hashlib
import json
from pathlib import Path
from .curriculum import ROOT, PROTOCOL


def stage(hypothesis, change, kind="skill"):
    if not isinstance(hypothesis, str) or not hypothesis.strip():
        raise ValueError("describe the predicted effect")
    if kind not in {"skill", "prompt", "harness", "curriculum", "memory", "retrieval"}:
        raise ValueError("outside candidate scope")
    if not isinstance(change, str) or not 0 < len(change.encode()) <= 16384:
        raise ValueError("invalid proposal")
    record = {"hypothesis": hypothesis, "kind": kind, "change": change,
              "parent": "g000", "status": "unreviewed", "generation": 1}
    data = json.dumps(record, sort_keys=True).encode()
    digest = hashlib.sha256(data).hexdigest()
    folder = ROOT / "runs/staging"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if folder.resolve() != ROOT.resolve() / "runs/staging":
        raise ValueError("redirected staging")
    if PROTOCOL["candidate_limit"] != 1 or PROTOCOL["generation_limit"] != 1:
        raise ValueError("unsupported proposal budget")
    # One exclusive slot. Rejected proposals stay in the history.
    with (folder / "g001.json").open("xb") as f:
        f.write(data)
    return digest
