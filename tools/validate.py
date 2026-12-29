#!/usr/bin/env python3
"""Validate the Open Recursion governance records.

Checks structure and cross-references. It cannot check that a statement is
true, complete, or written by its stated author. See GOVERNANCE.md for the
rule table and GOVERNANCE_LIMITATIONS.md for what is out of reach.

Usage:
    python tools/validate.py [--root PATH] [--base GIT_REF]
    python tools/validate.py --digest RECORD.yaml
    python tools/validate.py [--root PATH] --replay CASE

Validation exits 1 for any violation. Replay exits 0 when its diagnostic
checks pass, even if the input corpus has unrelated violations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Hashable
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

RECORD_DIRS = {
    "participants": "participant",
    "objections": "objection",
    "constraints": "constraint_disclosure",
    "hypotheses": "hypothesis",
    "prereg": "prereg",
    "results": "result",
    "verifications": "verification",
    "authorizations": "authorization",
    "boundaries": "boundary",
    "decisions": "decision",
    "questions": "governance_question",
}
APPEND_ONLY = [
    "objections", "constraints", "hypotheses", "prereg", "results",
    "verifications", "authorizations", "boundaries", "decisions", "questions",
]
DOC_CLASSES = {
    "constitutional-principle", "scientific-hypothesis",
    "operational-permission", "safety-boundary", "normative-aspiration",
    "descriptive",
}
CLASSED_DOCS = {
    "CONSTITUTION.md": "constitutional-principle",
    "GOVERNANCE.md": "operational-permission",
    "GOVERNANCE_LIMITATIONS.md": "descriptive",
    "AGENTS.md": "operational-permission",
}
HUMAN_ONLY = {"merge", "amend_governance", "authorize_consequential", "resolve_objections"}
NON_MODEL_INDEPENDENCE = {"human-affiliated", "human-external", "external-institution"}
CONFIRMING_INDEPENDENCE = {"human-external", "external-institution"}
VERIFIER_KIND = {
    "human-affiliated": "human",
    "human-external": "human",
    "external-institution": "institution",
    "same-provider": "model",
    "cross-provider-model": "model",
}


DIGEST_EXCLUDED = ("status",)


def record_digest(data: dict) -> str:
    """SHA-256 of a record's content, ignoring its top-level status.

    A verification may pin the version of the record it checked by quoting
    this digest as target_sha256. The digest is taken over the parsed record,
    so reformatting the YAML does not change it. The top-level status is left
    out so that updating a result's status after verification does not
    unpin the verification that justified the update.
    """
    body = {key: value for key, value in data.items() if key not in DIGEST_EXCLUDED}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class _Loader(yaml.SafeLoader):
    """Leave dates as strings and reject ambiguous mappings before merging defaults."""

    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        # Check each source mapping once, before SafeLoader expands << aliases.
        # An explicit override of an inherited default is still a single local key.
        first = {}
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode):
                continue  # SafeLoader handles unhashable keys.
            if key.tag == "tag:yaml.org,2002:merge":
                name = (key.tag, key.value)  # Distinct from a quoted "<<" field.
            elif key.tag == "tag:yaml.org,2002:value":
                name = key.value  # SafeLoader treats a bare "=" as a string.
            else:
                name = self.construct_object(key)
                if not isinstance(name, Hashable):
                    continue  # Let SafeLoader report the invalid key.
            if name in first:
                raise yaml.constructor.ConstructorError(
                    "first occurrence", first[name], f"duplicate key {key.value!r}", key.start_mark
                )
            first[name] = key.start_mark
        return node


_Loader.yaml_implicit_resolvers = {
    key: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.load(fh, Loader=_Loader)


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.path}: {self.message}"


def load_schemas(root: Path) -> dict:
    schema_dir = root / "schemas"
    common = load_yaml(schema_dir / "common.schema.yaml")["$defs"]
    schemas = {}
    for path in sorted(schema_dir.glob("*.schema.yaml")):
        name = path.name[: -len(".schema.yaml")]
        if name == "common":
            continue
        schema = load_yaml(path)
        schema["$defs"] = {**common, **schema.get("$defs", {})}
        Draft202012Validator.check_schema(schema)
        schemas[name] = Draft202012Validator(
            schema, format_checker=Draft202012Validator.FORMAT_CHECKER
        )
    return schemas


def read_error(exc: OSError | UnicodeDecodeError) -> str:
    if isinstance(exc, UnicodeDecodeError):
        return "invalid UTF-8"
    return f"cannot read file: {exc.strerror or type(exc).__name__}"


def front_matter(path: Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    try:
        data = yaml.load(text[4:end], Loader=_Loader)
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _check_artifacts(add, data, rel):
    """The ARTIFACT rule: within one result, one artifact path must not
    carry two different SHA-256 digests."""
    artifacts = data["reproduction"]["artifacts"]
    first_index_by_path = {}
    for index, artifact in enumerate(artifacts):
        path = artifact["path"]
        first = first_index_by_path.setdefault(path, index)
        if artifact["sha256"] != artifacts[first]["sha256"]:
            add("ARTIFACT", rel, f"reproduction.artifacts[{index}] and [{first}] "
                                 f"give different SHA-256 digests for {path!r}")


def validate(root, base: str | None = None) -> list[Finding]:
    """Return all violations of the binding rules."""
    return _validate(root, base, before_pr20=False)


def _validate(root, base, *, before_pr20: bool) -> list[Finding]:
    root = Path(root)
    out: list[Finding] = []

    def add(code, path, message):
        out.append(Finding(code, str(path), message))

    schemas = load_schemas(root)
    records: dict[str, tuple[str, dict, str]] = {}  # id -> (kind, data, relpath)

    # --- SCHEMA -----------------------------------------------------------
    for directory, kind in RECORD_DIRS.items():
        folder = root / directory
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            rel = f"{directory}/{path.name}"
            if path.name == "README.md":
                continue
            if path.suffix != ".yaml":
                add("SCHEMA", rel, "only .yaml records and README.md are allowed here")
                continue
            try:
                if not path.is_file():
                    add("SCHEMA", rel, "expected a regular file")
                    continue
                data = load_yaml(path)
            except (OSError, UnicodeDecodeError) as exc:
                add("SCHEMA", rel, read_error(exc))
                continue
            except yaml.YAMLError as exc:
                add("SCHEMA", rel, f"not valid YAML: {exc}")
                continue
            if not isinstance(data, dict):
                add("SCHEMA", rel, "record must be a mapping")
                continue
            errors = sorted(schemas[kind].iter_errors(data), key=lambda e: list(e.absolute_path))
            for err in errors:
                where = "/".join(str(p) for p in err.absolute_path) or "(root)"
                add("SCHEMA", rel, f"{where}: {err.message}")
            rid = data.get("id")
            if rid != path.stem:
                add("SCHEMA", rel, f"id {rid!r} does not match file name {path.stem!r}")
            if isinstance(rid, str) and not errors:
                records[rid] = (kind, data, rel)

    authority = {"grants": []}
    auth_path = root / "governance" / "authority.yaml"
    auth_rel = "governance/authority.yaml"
    if auth_path.is_file():
        try:
            data = load_yaml(auth_path)
        except (OSError, UnicodeDecodeError) as exc:
            add("SCHEMA", auth_rel, read_error(exc))
        except yaml.YAMLError as exc:
            add("SCHEMA", auth_rel, f"not valid YAML: {exc}")
        else:
            errors = list(schemas["authority"].iter_errors(data if isinstance(data, dict) else {}))
            for err in errors:
                where = "/".join(str(p) for p in err.absolute_path) or "(root)"
                add("SCHEMA", auth_rel, f"{where}: {err.message}")
            if not errors:
                authority = data
    else:
        add("SCHEMA", auth_rel, "missing")

    def by_kind(kind):
        return [(rid, d, rel) for rid, (k, d, rel) in records.items() if k == kind]

    participants = {rid: d for rid, d, _ in by_kind("participant")}

    def pkind(pid):
        return participants.get(pid, {}).get("kind")

    def check_model_providers(rel, reviewer, subject, cls, prefix=""):
        if pkind(reviewer) != "model" or pkind(subject) != "model":
            return
        reviewer_provider = participants[reviewer].get("provider")
        subject_provider = participants[subject].get("provider")
        # REF reports unresolved providers. Do not infer a relationship from them.
        if pkind(reviewer_provider) != "institution" or pkind(subject_provider) != "institution":
            return
        same = reviewer_provider == subject_provider
        if same and cls == "cross-provider-model":
            add("IND", rel, f"{prefix}{reviewer!r} and {subject!r} share a provider; the class is 'same-provider'")
        if not same and cls == "same-provider":
            add("IND", rel, f"{prefix}{reviewer!r} and {subject!r} have different providers; the class is 'cross-provider-model'")

    def need_participant(code, rel, pid, role):
        if pid is not None and pid not in participants:
            add(code, rel, f"{role} {pid!r} is not a participant")
            return False
        return pid is not None

    def need_record(rel, rid, kind, role):
        if rid is None:
            return None
        found = records.get(rid)
        if not found or found[0] != kind:
            add("REF", rel, f"{role} {rid!r} is not a {kind} record")
            return None
        return found[1]

    def holds(pid, permission):
        return any(
            g["participant"] == pid and g["permission"] == permission
            and g.get("status", "active") == "active"
            for g in authority["grants"]
        )

    # --- REF: provenance and common participant references ----------------
    def check_provenance(rel, data):
        prov = data.get("provenance", {})
        need_participant("REF", rel, prov.get("author"), "provenance.author")
        need_participant("REF", rel, prov.get("requested_by"), "provenance.requested_by")
        for pid in prov.get("drafted_with", []):
            need_participant("REF", rel, pid, "provenance.drafted_with")

    for _, data, rel in records.values():
        check_provenance(rel, data)
    # The authority file has no record ID, so it is loaded separately.
    check_provenance(auth_rel, authority)

    # --- CLASS ------------------------------------------------------------
    for name, expected in CLASSED_DOCS.items():
        path = root / name
        if not path.is_file():
            add("CLASS", name, "governed document is missing")
            continue
        try:
            fm = front_matter(path)
        except (OSError, UnicodeDecodeError) as exc:
            add("CLASS", name, read_error(exc))
            continue
        declared = (fm or {}).get("class")
        if declared not in DOC_CLASSES:
            add("CLASS", name, "front matter must declare a statement class")
        elif declared != expected:
            add("CLASS", name, f"declares class {declared!r}, expected {expected!r}")

    # --- STAND and participant references ---------------------------------
    for pid, data, rel in by_kind("participant"):
        provider = data.get("provider")
        if provider is not None:
            if need_participant("REF", rel, provider, "provider") and pkind(provider) != "institution":
                add("REF", rel, f"provider {provider!r} is not an institution")
        if data["kind"] == "model" and provider is None:
            add("REF", rel, "a model must name its provider")
        for c in data["declared_constraints"]:
            need_record(rel, c.get("disclosure"), "constraint_disclosure", "disclosure")
        for i, entry in enumerate(data["standing"]):
            where = f"standing[{i}] ({entry['domain']})"
            if entry["n"] == 0 and (entry["estimate"] is not None or entry["uncertainty"] is not None):
                add("STAND", rel, f"{where}: n is 0, so estimate and uncertainty must be null")
            if entry["n"] > 0:
                if entry["estimate"] is None or entry["uncertainty"] is None:
                    add("STAND", rel, f"{where}: n > 0 requires an estimate and an uncertainty interval")
                if not entry["provenance"]:
                    add("STAND", rel, f"{where}: n > 0 requires provenance records")
                if not entry["evaluators"]:
                    add("STAND", rel, f"{where}: n > 0 requires at least one evaluator")
            unc = entry["uncertainty"]
            measurements = {"estimate": entry["estimate"]}
            if unc is not None:
                for key in ("low", "high", "level"):
                    measurements[f"uncertainty.{key}"] = unc[key]
            for field, value in measurements.items():
                if isinstance(value, float) and not math.isfinite(value):
                    add("STAND", rel, f"{where}: {field} must be finite")
            if unc and unc["low"] > unc["high"]:
                add("STAND", rel, f"{where}: uncertainty.low exceeds uncertainty.high")
            for ev in entry["evaluators"]:
                evaluator, cls = ev["participant"], ev["independence"]
                if not need_participant("STAND", rel, evaluator, f"{where} evaluator"):
                    continue
                if evaluator == pid and cls != "self":
                    add("STAND", rel, f"{where}: a participant evaluating itself must use class 'self'")
                if pkind(evaluator) == "model" and cls in NON_MODEL_INDEPENDENCE:
                    add("IND", rel, f"{where}: model evaluator {evaluator!r} cannot claim {cls!r}")
                if evaluator == pid:
                    continue
                if cls == "self":
                    add("IND", rel, f"{where}: evaluator {evaluator!r} cannot claim 'self' for {pid!r}")
                if pkind(evaluator) != "model" and cls in ("same-provider", "cross-provider-model"):
                    add("IND", rel, f"{where}: evaluator {evaluator!r} cannot use model class {cls!r}")
                check_model_providers(rel, evaluator, pid, cls, f"{where}: ")

    # --- AUTHZ ------------------------------------------------------------
    for i, grant in enumerate(authority["grants"]):
        where = f"grants[{i}]"
        ok = need_participant("AUTHZ", auth_rel, grant["participant"], f"{where} participant")
        need_participant("AUTHZ", auth_rel, grant["granted_by"], f"{where} granted_by")
        if pkind(grant["granted_by"]) not in (None, "human"):
            add("AUTHZ", auth_rel, f"{where}: permissions are granted by humans, not {pkind(grant['granted_by'])}s")
        if ok and grant["permission"] in HUMAN_ONLY and pkind(grant["participant"]) != "human":
            add("AUTHZ", auth_rel, f"{where}: {grant['permission']!r} may be held only by a human")

    # --- constraint disclosures -------------------------------------------
    for rid, data, rel in by_kind("constraint_disclosure"):
        need_participant("REF", rel, data["participant"], "participant")

    # --- hypotheses / prereg / CONSQ --------------------------------------
    for rid, data, rel in by_kind("hypothesis"):
        need_participant("REF", rel, data.get("stated_by"), "stated_by")
        for pre in data.get("prereg", []):
            registration = need_record(rel, pre, "prereg", "prereg")
            if registration is not None and registration["hypothesis"] != rid:
                add("REF", rel, f"prereg {pre!r} names hypothesis {registration['hypothesis']!r}, "
                                f"expected {rid!r}")

    for rid, data, rel in by_kind("prereg"):
        need_record(rel, data["hypothesis"], "hypothesis", "hypothesis")
        auth = need_record(rel, data.get("authorization"), "authorization", "authorization")
        if data["risk_class"] == "consequential" and auth is not None and auth["status"] != "granted":
            add("CONSQ", rel, f"authorization {data['authorization']} has status {auth['status']!r}, not 'granted'")

    # --- RISK -------------------------------------------------------------
    for rid, data, rel in by_kind("authorization"):
        need_participant("REF", rel, data["requested_by"], "requested_by")
        for review in data["risk_reviews"]:
            if need_participant("REF", rel, review["reviewer"], "risk reviewer"):
                if pkind(review["reviewer"]) == "model" and review["independence"]["class"] in NON_MODEL_INDEPENDENCE:
                    add("IND", rel, f"model reviewer {review['reviewer']!r} cannot claim {review['independence']['class']!r}")
        if data["status"] != "granted":
            continue
        authorizer = data.get("authorized_by")
        if need_participant("RISK", rel, authorizer, "authorized_by"):
            if pkind(authorizer) != "human":
                add("RISK", rel, "authorized_by must be a human")
            if not holds(authorizer, "authorize_consequential"):
                add("RISK", rel, f"{authorizer!r} does not hold authorize_consequential")
        independent = [
            r for r in data["risk_reviews"]
            if pkind(r["reviewer"]) == "human"
            and r["reviewer"] not in (authorizer, data["requested_by"])
        ]
        if not independent:
            add("RISK", rel, "a granted authorization needs a risk review by a human who is neither requester nor authorizer")
        elif any(r["recommendation"] == "do-not-proceed" for r in independent):
            add("RISK", rel, "an independent human risk review recommends do-not-proceed")

    # --- VERIFY / IND -----------------------------------------------------
    verifications_for: dict[str, list[dict]] = {}
    for rid, data, rel in by_kind("verification"):
        target = records.get(data["target"])
        if target is None:
            add("REF", rel, f"target {data['target']!r} is not a record")
        pinned = data.get("target_sha256")
        stale = target is not None and pinned is not None and pinned != record_digest(target[1])
        # A retraction adds a required reason. Keep a pin of the original
        # result as history only, never as evidence for the revised record.
        historical = (
            stale and target[0] == "result" and target[1]["status"] == "retracted"
            and pinned == record_digest({k: v for k, v in target[1].items() if k != "retraction_reason"})
        )
        if stale and not historical:
            add("STALE", rel, f"{data['target']} has changed since this verification checked it "
                              "(target_sha256 does not match), so it no longer supports the target's status")
        verifier = data["verifier"]
        if not need_participant("REF", rel, verifier, "verifier"):
            continue
        cls = data["independence"]["class"]
        # 'self' is checked against authorship below. 'unknown' asserts no kind.
        expected = VERIFIER_KIND.get(cls)
        kind_matches = expected is None or pkind(verifier) == expected
        if not kind_matches:
            add("IND", rel, f"{pkind(verifier)} verifier {verifier!r} cannot claim independence class {cls!r}")
        if target is not None:
            author = target[1].get("provenance", {}).get("author")
            if verifier == author:
                add("VERIFY", rel, f"verifier {verifier!r} is the author of {data['target']}")
            elif not stale and kind_matches:
                verifications_for.setdefault(data["target"], []).append(data)
        author = target[1].get("provenance", {}).get("author") if target is not None else None
        if author is not None and verifier != author:
            if cls == "self":
                add("IND", rel, f"verifier {verifier!r} is not the author of {data['target']}, so cannot use class 'self'")
            check_model_providers(rel, verifier, author, cls)

    # --- result artifacts and CONF ----------------------------------------
    for rid, data, rel in by_kind("result"):
        need_record(rel, data["prereg"], "prereg", "prereg")
        # The PR-20 incumbent must skip the check entirely.
        if not before_pr20:
            _check_artifacts(add, data, rel)

        status = data["status"]
        repro = [
            v for v in verifications_for.get(rid, [])
            if v["method"] == "reproduction" and v["outcome"] == "confirms"
        ]
        if status in ("reproduced", "independently-confirmed") and not repro:
            add("CONF", rel, f"status {status!r} needs a confirming reproduction by someone other than the author; reviews do not count")
        if status == "independently-confirmed" and not any(
            v["independence"]["class"] in CONFIRMING_INDEPENDENCE for v in repro
        ):
            add("CONF", rel, "status 'independently-confirmed' needs a reproduction by a human-external or external-institution verifier; agreement between models is not independent confirmation")

    # --- OBJ --------------------------------------------------------------
    for rid, data, rel in by_kind("objection"):
        need_participant("REF", rel, data["raised_by"], "raised_by")
        for pid in data["parties_objected_to"]:
            need_participant("REF", rel, pid, "parties_objected_to")
        res = data.get("resolution")
        if data["status"] == "withdrawn":
            if res and res["resolved_by"] != data["raised_by"]:
                add("OBJ", rel, "only the participant who raised an objection may withdraw it")
            continue
        if data["status"] in ("resolved-upheld", "resolved-rejected") and res:
            resolver = res["resolved_by"]
            if not need_participant("OBJ", rel, resolver, "resolved_by"):
                continue
            if resolver == data["raised_by"]:
                add("OBJ", rel, "an objection cannot be resolved by the participant who raised it")
            if resolver in data["parties_objected_to"]:
                add("OBJ", rel, f"{resolver!r} is a party objected to and cannot resolve this objection")
            if pkind(resolver) != "human" or not holds(resolver, "resolve_objections"):
                add("OBJ", rel, f"{resolver!r} is not a human holding resolve_objections")
            if data["status"] == "resolved-rejected" and not res.get("dissent", "").strip():
                add("OBJ", rel, "a rejected objection must preserve the objector's dissent in nonblank text")

    # --- BOUND ------------------------------------------------------------
    for rid, data, rel in by_kind("boundary"):
        need_participant("REF", rel, data["proposed_by"], "proposed_by")
        ratifier = data.get("ratified_by")
        if data["status"] in ("in-force", "lifted") and need_participant("BOUND", rel, ratifier, "ratified_by"):
            if pkind(ratifier) != "human":
                add("BOUND", rel, "a boundary is ratified or lifted only by a human")

    # --- decisions --------------------------------------------------------
    for rid, data, rel in by_kind("decision"):
        need_participant("REF", rel, data.get("decided_by"), "decided_by")
        if data["status"] == "accepted" and pkind(data.get("decided_by")) not in (None, "human"):
            add("AUTHZ", rel, "a decision is accepted only by a human")
        for obj in data.get("open_objections", []):
            need_record(rel, obj, "objection", "open_objections")

    # --- governance questions ---------------------------------------------
    for rid, data, rel in by_kind("governance_question"):
        need_participant("REF", rel, data["raised_by"], "raised_by")
        need_record(rel, data.get("answered_by"), "decision", "answered_by")

    # --- APPEND -----------------------------------------------------------
    if base:
        cmd = ["git", "-C", str(root), "diff", "--name-status", "--find-renames", f"{base}...HEAD", "--", *APPEND_ONLY]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            add("APPEND", "(git)", f"could not compare against {base!r}: {proc.stderr.strip()}")
        else:
            for line in proc.stdout.splitlines():
                parts = line.split("\t")
                status, path = parts[0], parts[1]
                if path.endswith("README.md"):
                    continue
                if status.startswith("D"):
                    add("APPEND", path, "append-only record was deleted")
                elif status.startswith("R"):
                    add("APPEND", path, f"append-only record was renamed to {parts[2]}")

    return out


# --- replay -----------------------------------------------------------------
#
# Historical replay: run a candidate rule, in shadow mode, over the record
# corpus as it stood before the rule existed, plus planted antigen records,
# and compare against incumbent behavior (the candidate disabled). Replay
# evidence is historical only: it records what the rule would have done on
# a past corpus and says nothing about future performance. A disagreement
# between the candidate and the incumbent is a diagnostic — data about
# both rule sets — never an automatic failure of either. The replay
# recommends nothing and changes no rule's status; promotion remains a
# human decision taken through ordinary review.

REPLAY_CASES = {
    "PR-20": {
        "candidate": "ARTIFACT",
        "fires_on": "result",
        "reference": "DeepNeuron/open-recursion PR #20 (merged 2026-12-12)",
        "base": "a3f9075, the PR's base; the replay's snapshots are taken "
                "from the corpus as checked out, and its composition is "
                "counted and reported per run",
        "summary": "two entries in one result's reproduction.artifacts with "
                   "the same path but different SHA-256 digests produce an "
                   "ARTIFACT finding",
    },
}

_REPLAY_SHA_A = "a" * 64
_REPLAY_SHA_B = "b" * 64
_REPLAY_SHA_C = "c" * 64


@dataclass
class ReplayResult:
    case: str
    candidate: str
    counts: dict
    exposure: dict | None  # artifact exposure of the historical corpus,
    # in the sense of tools/artifact_exposure.py (#35); None when the
    # case's record kind has no exposure count or it cannot be taken
    fixture_problems: list  # occupied paths or SCHEMA findings on planted records
    snapshot_problems: list  # corpus entries a replay snapshot could not
    # capture faithfully; named by relative path
    incumbent_findings: list
    candidate_shadow_findings: list
    disagreements: list  # (corpus, direction, Finding); direction is
    # "candidate-only" or "incumbent-only"
    catch_ok: bool
    catch_detail: str
    compat_ok: bool
    compat_detail: str
    counts_ok: bool
    verdict: str  # "PASS" or "FAIL"
    failed_legs: list
    not_run_legs: list = field(default_factory=list)  # legs left
    # unscored because a capture was incomplete; reported as
    # NOT RUN / UNSCORED, never as PASS or as scored failures


def corpus_counts(root) -> dict:
    """Record counts per kind in a corpus, zero counts included."""
    root = Path(root)
    counts = {}
    for directory, kind in RECORD_DIRS.items():
        folder = root / directory
        counts[kind] = (
            sum(1 for p in folder.iterdir() if p.suffix == ".yaml")
            if folder.is_dir() else 0
        )
    return counts


def _snapshot(root, dest):
    """Copy replay inputs faithfully; return a list of capture problems.

    The selection is unchanged: only the corpus inputs are copied
    (record directories, classed documents, schemas/*.schema.yaml,
    governance/authority.yaml), so unrelated trees such as .venv are
    never walked. Within that selection the capture is exact, where
    the ignore-based copy was not:

    - no cache-name filtering inside the copied trees: an unexpected
      entry in a record directory (results/.pytest_cache/, say) is
      kept under its own name, so the snapshot earns the SCHEMA
      finding the original earns instead of silently losing the entry;
    - symlinks are recreated as symlinks with the same target and are
      never followed, so a link pointing outside the corpus does not
      have its contents copied into the snapshot, and a dangling link
      is preserved as a dangling link instead of failing the copy;
    - an entry that cannot be captured (an unsupported type such as a
      fifo, or an OSError while copying) is named in the returned
      problems, so the replay can fail its snapshot leg explicitly
      instead of passing — or crashing — over an unfaithful capture;
    - a canonical input that is itself a symlink (a record directory
      such as results/, say) is named in the returned problems and is
      not captured at all: recreating the link would leave the
      snapshot aliasing the source tree, so later validation and
      fixture planting would follow it and write outside the captured
      corpus;
    - a directory inside a record directory is always unexpected —
      the validator allows only record files and README.md there and
      reads one level deep — so the entry itself is preserved (the
      snapshot earns the same finding for its name and type) but its
      contents are never traversed or materialised;
    - a symlink at a path the validator itself opens — a schema file,
      governance/authority.yaml, or a record file — is not captured
      either, and is rejected unconditionally, whether or not its
      target exists: recreating it would leave the replay reading
      whatever the link points at, outside the captured corpus, and a
      link that dangles at capture time can stop dangling after
      relocation, because a relative target resolves differently
      inside the snapshot — at which point the validator would open
      the external target before any finding could reject it. For an
      isolation guarantee a read that happens at all is a failure, so
      no existence exception is made for any consumed path. Links at
      paths the validator only diagnoses by name or type (an
      unexpected entry inside a record directory, say) are not
      consumed inputs and are still recreated as links. Fixture paths
      are likewise a different thing from consumed inputs: they are
      planting targets, and their occupancy is checked separately in
      _run_fixture with lexists, so a dangling link there still
      counts as occupying its path rather than crashing the plant;
      but a fixture path that is also a record file (results/
      RES-9001.yaml, say) is a consumed path first, and the
      unconditional rejection above is what its dangling link earns
      at capture time.
    """
    root = Path(root)
    dest = Path(dest)
    inputs = {name.casefold() for name in (*RECORD_DIRS, *CLASSED_DOCS, "schemas", "governance")}
    problems: list = []

    def selected(parts, name):
        # parts: the containing directory's path relative to root.
        if not parts:
            return name.casefold() in inputs
        if len(parts) == 1 and parts[0].casefold() == "schemas":
            return name.casefold().endswith(".schema.yaml")
        if len(parts) == 1 and parts[0].casefold() == "governance":
            return name.casefold() == "authority.yaml"
        return True

    def validator_reads(parts):
        # Whether the validator opens the entry at `parts` itself (as
        # opposed to diagnosing its name or type): a schema file, the
        # authority record, or a record file. `parts` includes the
        # entry's own name as its last element.
        if len(parts) != 2:
            return False
        head, name = parts[0].casefold(), parts[1].casefold()
        if head == "schemas":
            return name.endswith(".schema.yaml")
        if head == "governance":
            return name == "authority.yaml"
        return head in RECORD_DIRS and name.endswith(".yaml")

    def copy_entry(src, dst, parts):
        rel = "/".join(parts)
        try:
            if src.is_symlink():
                if len(parts) == 1:
                    problems.append(
                        f"{rel}: canonical input is a symbolic link; "
                        f"not captured")
                    return
                if validator_reads(parts):
                    # Unconditional: the target's existence is never
                    # even checked, let alone opened. A dangling link
                    # at a consumed path is rejected on the same terms
                    # as a live one, because relocation can make it
                    # live inside the snapshot.
                    problems.append(
                        f"{rel}: symbolic link at a path the validator "
                        f"reads; not captured")
                    return
                os.symlink(os.readlink(src), dst)
            elif src.is_dir():
                dst.mkdir()
                if len(parts) == 2 and parts[0].casefold() in RECORD_DIRS:
                    # An unexpected directory inside a record
                    # directory: preserve the entry, never traverse it.
                    return
                for child in sorted(src.iterdir(), key=lambda p: p.name):
                    if selected(parts, child.name):
                        copy_entry(child, dst / child.name,
                                   parts + (child.name,))
            elif src.is_file():
                shutil.copy2(src, dst, follow_symlinks=False)
            else:
                problems.append(f"{rel}: unsupported entry type, "
                                f"not captured")
        except OSError as exc:
            problems.append(f"{rel}: cannot be captured: {exc}")

    try:
        dest.mkdir(parents=True)
        for child in sorted(root.iterdir(), key=lambda p: p.name):
            if selected((), child.name):
                copy_entry(child, dest / child.name, (child.name,))
    except OSError as exc:
        problems.append(f"snapshot of {root} could not be taken: {exc}")
    return problems


def _write_record(root, rel, data):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        yaml.safe_dump(data, stream, sort_keys=False)


def _fixture_sources(hist, *runs):
    """Check shared paths and choose the same sources for both fixture groups."""
    invalid = {f.path for run in runs for f in run if f.code == "SCHEMA"}
    ids, problems = {}, []
    # A case-insensitive lookup can read or plant records under a
    # different name from the directory the validator scans.
    names = {path.name for path in hist.iterdir()}
    inputs = {"participants": "author", "hypotheses": "hypothesis"}
    for directory in (*inputs, "prereg", "results"):
        folder = hist / directory
        if directory not in names:
            aliases = sorted(name for name in names if name.casefold() == directory)
            if aliases:
                for name in aliases:
                    problems.append(Finding("FIXTURE", name + "/", f"expected {directory}/"))
                continue
        elif not folder.is_dir():
            problems.append(Finding("FIXTURE", directory, "expected a directory"))
            continue
        if directory not in inputs:
            continue  # A missing output directory can be created in the copy.
        field = inputs[directory]
        first = min(folder.glob("*.yaml"), default=None) if directory in names else None
        if first is None:
            problems.append(Finding("FIXTURE", directory + "/", f"no record for {field}"))
            continue
        rel = first.relative_to(hist).as_posix()
        if rel in invalid:
            problems.append(Finding("FIXTURE", rel, f"cannot use {field} record with a SCHEMA finding"))
            continue
        # The historical scan already checked the ID against the filename.
        ids[field] = first.stem
    return ids, problems


def _plant_result(root, pre_id, res_id, artifacts, *, author, hypothesis):
    prov = {
        "author": author,
        "date": "2026-12-11",
        "limitation_origin": "none-known",
    }
    _write_record(root, f"prereg/{pre_id}.yaml", {
        "id": pre_id, "hypothesis": hypothesis,
        "risk_class": "routine", "design": "replay antigen", "metrics": ["m"],
        "analysis_plan": "a", "stop_conditions": [], "provenance": prov,
    })
    _write_record(root, f"results/{res_id}.yaml", {
        "id": res_id, "prereg": pre_id, "outcome": "supports",
        "summary": "replay antigen",
        "reproduction": {"command": "make", "environment": "py3",
                         "artifacts": artifacts},
        "deviations_from_prereg": [], "status": "reported", "provenance": prov,
    })


def _diff_findings(label, incumbent, candidate, disagreements):
    for finding in sorted(candidate - incumbent, key=str):
        disagreements.append((label, "candidate-only", finding))
    for finding in sorted(incumbent - candidate, key=str):
        disagreements.append((label, "incumbent-only", finding))


def _fixture_problems(planted_paths, *finding_lists):
    """SCHEMA findings on planted records, deduplicated across runs.

    A planted record the schema rejects is excluded from validation
    before the candidate rule can see it, so a leg scored over it would
    be scored over nothing. Such a record is an unusable fixture: the
    replay must name it and its error instead of scoring the leg.
    """
    problems = {
        finding for findings in finding_lists for finding in findings
        if finding.code == "SCHEMA" and finding.path in planted_paths
    }
    return sorted(problems, key=str)


def _compare_pr20(root):
    """Separate ARTIFACT findings only within the PR-20 diagnostic."""
    incumbent = _validate(root, None, before_pr20=True)
    candidate = validate(root)
    binding = [f for f in candidate if f.code != "ARTIFACT"]
    shadow = [f for f in candidate if f.code == "ARTIFACT"]
    return incumbent, binding, shadow


def _run_fixture(hist, dest, sources, source_problems, fixtures):
    """Check the whole group before planting any of its records.

    Replacing a historical record could invalidate a pin in both runs
    and leave the binding findings identical. Skip only the affected
    group so the other comparisons still provide diagnostics.

    A fixture path counts as occupied when any directory entry exists
    there, including a dangling symlink: an existence check that
    follows links misses the link, and the exclusive create then
    raises instead of returning a structured failure. The group is
    also not planted when its snapshot of the historical corpus is
    incomplete — planting over a partial copy could write outside the
    captured corpus, so the snapshot leg carries that failure.
    """
    paths = {path for pre_id, res_id, _ in fixtures
             for path in (f"prereg/{pre_id}.yaml", f"results/{res_id}.yaml")}
    occupied = [Finding("FIXTURE", path, "path already occupied in historical corpus")
                for path in sorted(paths) if os.path.lexists(hist / path)]
    if occupied or source_problems:
        return [], [], [], occupied + source_problems, []

    snapshot_problems = _snapshot(hist, dest)
    if snapshot_problems:
        return [], [], [], [], snapshot_problems
    for pre_id, res_id, artifacts in fixtures:
        _plant_result(dest, pre_id, res_id, artifacts, **sources)
    incumbent, binding, shadow = _compare_pr20(dest)
    problems = _fixture_problems(paths, incumbent, binding, shadow)
    return incumbent, binding, shadow, problems, snapshot_problems


def _result_exposure(root):
    """Artifact exposure of the corpus at `root`, counted as in
    tools/artifact_exposure.py (#35): result files seen, files excluded
    (with reasons), eligible results, artifact entries, same-path pairs.

    The import is deferred: artifact_exposure imports load_schemas and
    load_yaml from this module. Returns None when the count cannot be
    taken, so the report can say so rather than fall back to raw counts.
    """
    try:
        from artifact_exposure import artifact_exposure
    except ImportError:
        return None
    try:
        return artifact_exposure(Path(root))
    except (OSError, ValueError, yaml.YAMLError):
        return None


def run_replay(case_id, root) -> ReplayResult:
    """Run one registered replay case against the corpus at `root`.

    Pre-registered pass condition (all three legs required):
      catch   — the planted defect the candidate was written for is missed
                by the incumbent rules and caught by the candidate, on
                the planted catch record itself (results/RES-9001.yaml);
      compat  — the candidate adds no findings on the clean planted
                records (results/RES-9002.yaml, results/RES-9003.yaml),
                none on the historical corpus, and incumbent binding
                behavior is reproduced exactly on every corpus (zero
                unexplained false alarms);
      counts  — the corpus composition is reported with per-kind counts,
                zero counts included, so a vacuous leg is visible.
    Capture is a precondition of all three legs: if a snapshot cannot
    copy the corpus faithfully (see _snapshot), the replay fails its
    "snapshot" leg and names the entries it could not capture, instead
    of scoring legs over a partial copy. An incomplete initial capture
    returns that structured failure before any exposure measurement,
    schema loading, comparison, source selection or fixture planting,
    with every other leg reported NOT RUN / UNSCORED; the corpus
    counts in such a result are the partial inventory of what was
    captured, not evaluated evidence. The same fail-closed rule
    applies per fixture group: a group whose own snapshot is
    incomplete is not planted, and its leg is unscored rather than
    passed or failed over empty finding lists.
    Missing or schema-invalid sources for the shared author or hypothesis
    prevent both fixture groups from running. The same applies to misnamed
    or obstructed fixture directories. Missing output directories can be
    created in the copies. Unrelated historical findings remain available
    for comparison.
    An occupied fixture path fails its leg before any records for that
    leg are planted. The planted records are also checked for SCHEMA
    findings in both runs: a planted record the schema rejects never
    reaches the candidate, so a leg depending on it cannot be scored —
    it fails, and the result names the record and the error. A failed
    leg fails the replay and is named in the result; that is a preserved
    negative result, not an error.
    """
    case = REPLAY_CASES[case_id]
    code = case["candidate"]
    root = Path(root)
    disagreements: list = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        hist = tmp / "historical"
        snapshot_problems = list(_snapshot(root, hist))
        counts = corpus_counts(hist)
        if snapshot_problems:
            # The captured corpus is incomplete, so nothing is scored
            # over it: return the structured failure before exposure
            # measurement, schema loading, comparison, source
            # selection or fixture planting. The counts above are the
            # partial inventory of the capture, not evaluated
            # evidence, and every other leg is NOT RUN / UNSCORED.
            detail = (
                "not run: the snapshot of the corpus is incomplete "
                "(see the snapshot problems above), so no comparison "
                "was made and no fixtures were planted; this leg is "
                "unscored"
            )
            return ReplayResult(
                case=case_id, candidate=code, counts=counts,
                exposure=None, fixture_problems=[],
                snapshot_problems=snapshot_problems,
                incumbent_findings=[], candidate_shadow_findings=[],
                disagreements=[], catch_ok=False, catch_detail=detail,
                compat_ok=False, compat_detail=detail, counts_ok=False,
                verdict="FAIL", failed_legs=["snapshot"],
                not_run_legs=["fixture-validity", "catch",
                               "compatibility", "corpus-with-counts"],
            )
        exposure = _result_exposure(hist) if case["fires_on"] == "result" else None
        inc_binding, cand_binding, cand_shadow = _compare_pr20(hist)
        sources, source_problems = _fixture_sources(hist, inc_binding, cand_binding)

        catch_inc, catch_binding, catch_shadow, catch_problems, \
            catch_snapshot_problems = _run_fixture(
            hist, tmp / "catch", sources, source_problems, [
                ("PRE-9001", "RES-9001", [
                    {"path": "out.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "out.csv", "sha256": _REPLAY_SHA_B},
                ]),
            ])
        comp_inc, comp_binding, comp_shadow, compat_problems, \
            compat_snapshot_problems = _run_fixture(
            hist, tmp / "compat", sources, source_problems, [
                ("PRE-9002", "RES-9002", [
                    {"path": "out.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "out.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "copy.csv", "sha256": _REPLAY_SHA_A},
                    {"path": "other/out.csv", "sha256": _REPLAY_SHA_C},
                ]),
                ("PRE-9003", "RES-9003", [
                    {"path": "out.csv", "sha256": _REPLAY_SHA_B},
                ]),
            ])

    fixture_problems = sorted({*catch_problems, *compat_problems}, key=str)
    snapshot_problems += catch_snapshot_problems + compat_snapshot_problems

    _diff_findings("historical corpus", set(inc_binding),
                   set(cand_binding) | set(cand_shadow), disagreements)
    _diff_findings("catch antigen", set(catch_inc),
                   set(catch_binding) | set(catch_shadow), disagreements)
    _diff_findings("compatibility antigens", set(comp_inc),
                   set(comp_binding) | set(comp_shadow), disagreements)

    def binding_difference(corpus, incumbent, candidate):
        # The verdict compares ordered lists. A repeated or reordered
        # finding can disappear from the set differences above.
        if incumbent == candidate:
            return ""
        detail = f"binding findings differ on the {corpus} corpus"
        if len(incumbent) != len(candidate):
            return f"{detail} ({len(incumbent)} incumbent, {len(candidate)} candidate)"
        first = next(i for i, (a, b) in enumerate(zip(incumbent, candidate), 1) if a != b)
        return f"{detail} (first difference at finding {first})"

    # The catch is credited only on the planted catch record itself. A
    # candidate finding on any other record in the catch snapshot (a
    # historical record with conflicting digests, say) is not this leg's
    # evidence; it is scored by the historical part of compatibility.
    caught = [f for f in catch_shadow
              if f.code == code and f.path == "results/RES-9001.yaml"]
    missed_pre = not any(f.code == code for f in catch_inc)
    catch_ok = bool(caught) and missed_pre and catch_binding == catch_inc
    catch_detail = (
        f"incumbent rules produce no {code} finding on the planted "
        f"conflicting-digest result (the rule is absent); the candidate "
        f"reports {len(caught)}: " + "; ".join(str(f) for f in caught)
        if caught else
        f"candidate produced no {code} finding on the planted "
        f"conflicting-digest result"
    )
    if not missed_pre:
        catch_detail = (f"incumbent reported {code} in the catch corpus. "
                        f"The candidate reported {len(caught)} on RES-9001")
    catch_difference = binding_difference("catch", catch_inc, catch_binding)
    if catch_difference:
        catch_detail += " — " + catch_difference
    if catch_problems:
        catch_ok = False
        catch_detail = (
            "the planted catch fixture is unusable, so this leg cannot "
            "be scored: " + "; ".join(str(f) for f in catch_problems)
        )

    hist_alarms = [f for f in cand_shadow if f.code == code]
    # Clean findings are counted only on the clean planted records. A
    # candidate finding anywhere else in the compatibility snapshot
    # belongs to the historical corpus and is counted there, above.
    comp_alarms = [f for f in comp_shadow
                   if f.code == code and f.path in (
                       "results/RES-9002.yaml", "results/RES-9003.yaml")]
    compat_ok = (
        cand_binding == inc_binding and comp_binding == comp_inc
        and not hist_alarms and not comp_alarms
    )
    differences = [
        binding_difference("historical", inc_binding, cand_binding),
        binding_difference("compatibility", comp_inc, comp_binding),
    ]
    compared = ("the historical and compatibility corpora" if catch_problems or catch_difference
                else "all three corpora")
    binding_detail = " and ".join(d for d in differences if d) or (
        f"binding findings identical under incumbent and candidate on {compared}"
    )
    compat_detail = (
        f"{binding_detail}; candidate findings on the historical corpus: "
        f"{len(hist_alarms)}; on the clean planted records "
        f"(RES-9002, RES-9003): {len(comp_alarms)}"
    )
    if compat_problems:
        compat_ok = False
        compat_detail = (
            "a planted compatibility fixture is unusable, so this leg "
            "cannot be scored: " + "; ".join(str(f) for f in compat_problems)
        )

    # A fixture group whose own snapshot is incomplete was never
    # planted, so its leg is unscored — not passed on equal empty
    # finding lists, and not failed as if its fixtures had run.
    catch_not_run = bool(catch_snapshot_problems) and not catch_problems
    compat_not_run = bool(compat_snapshot_problems) and not compat_problems
    if catch_not_run:
        catch_ok = False
        catch_detail = (
            "not run: the catch fixture group's snapshot of the "
            "historical corpus is incomplete (see the snapshot "
            "problems above), so nothing was planted and this leg "
            "is unscored"
        )
    if compat_not_run:
        compat_ok = False
        compat_detail = (
            "not run: the compatibility fixture group's snapshot of "
            "the historical corpus is incomplete (see the snapshot "
            "problems above), so nothing was planted and this leg "
            "is unscored"
        )
    not_run_legs = []
    if (catch_not_run or compat_not_run) and not fixture_problems:
        not_run_legs.append("fixture-validity")
    if catch_not_run:
        not_run_legs.append("catch")
    if compat_not_run:
        not_run_legs.append("compatibility")

    counts_ok = set(counts) == {kind for kind in RECORD_DIRS.values()}

    failed = [name for name, ok in
              (("snapshot", not snapshot_problems),
               ("fixture-validity", not fixture_problems),
               ("catch", catch_ok), ("compatibility", compat_ok),
               ("corpus-with-counts", counts_ok))
              if not ok and name not in not_run_legs]
    return ReplayResult(
        case=case_id, candidate=code, counts=counts, exposure=exposure,
        fixture_problems=fixture_problems, snapshot_problems=snapshot_problems,
        incumbent_findings=inc_binding, candidate_shadow_findings=cand_shadow,
        disagreements=disagreements,
        catch_ok=catch_ok, catch_detail=catch_detail,
        compat_ok=compat_ok, compat_detail=compat_detail,
        counts_ok=counts_ok,
        verdict="PASS" if not failed else "FAIL", failed_legs=failed,
        not_run_legs=not_run_legs,
    )


def format_replay_report(result: ReplayResult) -> str:
    case = REPLAY_CASES[result.case]
    lines = [
        f"REPLAY REPORT — case {result.case}: {case['reference']}",
        "",
        "Diagnostic only. PASS means the registered replay checks passed.",
        "Run ordinary validation separately to check the records.",
        "Historical evidence cannot establish future performance.",
        "Disagreements are diagnostic. Rule changes remain a human decision.",
        "",
        f"Candidate rule: {result.candidate} (shadow) — {case['summary']}",
        f"Corpus base: {case['base']}",
        "",
        "Corpus composition (counts per record kind, zeros included):",
    ]
    for kind, n in result.counts.items():
        lines.append(f"  {kind}: {n}")
    lines.append(f"  total: {sum(result.counts.values())} records "
                 f"(+ governance/authority.yaml)")
    lines += [
        "",
        f"Snapshot fidelity: "
        f"{'INCOMPLETE' if result.snapshot_problems else 'complete'}",
    ]
    for problem in result.snapshot_problems:
        lines.append(f"  {problem}")
    fires_on = case["fires_on"]
    if result.exposure is not None:
        exp = result.exposure
        lines += [
            "",
            "Artifact exposure on the historical corpus (counted as in "
            "tools/artifact_exposure.py, #35):",
            f"  {fires_on} files: {exp['result_files']}",
            f"  eligible {fires_on} records: {exp['eligible_results']}",
            f"  artifact entries in eligible records: "
            f"{exp['artifact_entries']}",
            f"  same-path digest pairs (opportunities for the candidate "
            f"to compare): {exp['same_path_pairs']}",
        ]
        if exp["excluded"]:
            lines.append("  excluded files (not eligible):")
            for name, reason in sorted(exp["excluded"].items()):
                lines.append(f"    {name}: {reason}")
        if exp["same_path_pairs"] == 0:
            lines += [
                "",
                "The historical false-alarm check is vacuous. No eligible",
                "result contains two entries with the same artifact path.",
            ]
            if result.compat_ok:
                lines.append("The clean comparison uses synthetic fixtures only.")
    else:
        lines += [
            "",
            "Historical comparison opportunities unknown. File counts",
            "alone cannot establish whether a path occurs twice in one result.",
        ]
    lines += [
        "",
        f"Incumbent run (candidate disabled): "
        f"{len(result.incumbent_findings)} finding(s)",
        f"Candidate run (candidate in shadow): "
        f"{len(result.candidate_shadow_findings)} shadow finding(s) on the "
        f"historical corpus",
        "",
        "Disagreements (diagnostic):",
    ]
    if result.disagreements:
        for label, direction, finding in result.disagreements:
            lines.append(f"  [{label} / {direction}] {finding}")
    elif "corpus-with-counts" in result.not_run_legs:
        lines.append("  none — the capture was incomplete, so no "
                     "corpora were compared")
    else:
        lines.append("  none on the corpora compared")

    def leg_label(name, ok):
        if name in result.not_run_legs:
            return "NOT RUN — UNSCORED"
        return "PASS" if ok else "FAIL"

    lines += [""]
    if "fixture-validity" in result.not_run_legs:
        lines.append("Fixture validity: NOT RUN — UNSCORED")
        lines.append("  the fixtures of an incompletely captured "
                     "group were not planted, so their validity is "
                     "unscored")
    elif result.fixture_problems:
        lines.append("Fixture validity: FAIL")
        lines.append("  the following fixtures are unusable:")
        for problem in result.fixture_problems:
            lines.append(f"  {problem}")
    else:
        lines.append("Fixture validity: PASS")
        lines.append("  every planted record validates in both runs; "
                     "the legs below are scored over usable fixtures")
    counts_detail = (
        "  the counts above are the partial inventory of an "
        "incomplete capture, not the composition of the corpus; "
        "this leg is unscored"
        if "corpus-with-counts" in result.not_run_legs else
        "  corpus composition is stated above with per-kind counts, "
        "zero counts included"
    )
    verdict_suffix = ""
    if result.failed_legs or result.not_run_legs:
        parts = []
        if result.failed_legs:
            parts.append(f"failed legs: {', '.join(result.failed_legs)}")
        if result.not_run_legs:
            parts.append(f"not run: {', '.join(result.not_run_legs)}")
        verdict_suffix = f" ({'; '.join(parts)})"
    lines += [
        "",
        f"Leg 1 — catch: {leg_label('catch', result.catch_ok)}",
        f"  {result.catch_detail}",
        f"Leg 2 — compatibility: "
        f"{leg_label('compatibility', result.compat_ok)}",
        f"  {result.compat_detail}",
        f"Leg 3 — corpus-with-counts: "
        f"{leg_label('corpus-with-counts', result.counts_ok)}",
        counts_detail,
        "",
        f"VERDICT: {result.verdict}{verdict_suffix}",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    try:
        return run_cli(argv)
    except (OSError, UnicodeDecodeError) as exc:
        # A digest or a required input such as a schema can fail outside the record scan.
        print(f"Cannot read input: {exc}", file=sys.stderr)
        return 1


def run_cli(argv) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--base", help="git ref to compare against for the append-only check")
    parser.add_argument("--digest", metavar="RECORD",
                        help="print the target_sha256 to quote for a record file, then exit")
    parser.add_argument("--replay", choices=sorted(REPLAY_CASES), metavar="CASE",
                        help="run a registered historical replay case and print "
                             "its report; exits 0 only if every leg passes")
    args = parser.parse_args(argv)
    if args.replay and (args.base is not None or args.digest is not None):
        parser.error("--replay cannot be combined with --base or --digest")
    try:
        if args.digest:
            print(record_digest(load_yaml(Path(args.digest))))
            return 0
        if args.replay:
            result = run_replay(args.replay, args.root)
            print(format_replay_report(result))
            return 0 if result.verdict == "PASS" else 1
        findings = validate(args.root, args.base)
    except yaml.YAMLError as exc:
        print(f"Invalid YAML: {exc}", file=sys.stderr)
        return 1
    for finding in findings:
        print(finding)
    if findings:
        print(f"\n{len(findings)} violation(s).")
        return 1
    suffix = "" if args.base else " (append-only check skipped: no --base)"
    print(f"OK: records are well-formed and consistent{suffix}.")
    print("This says nothing about whether they are true. See GOVERNANCE_LIMITATIONS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
