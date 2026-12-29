"""Serialize writes, retain original statements and derive task-specific estimates."""
import hashlib
import json
import math
import re
import secrets
import sqlite3
from contextlib import closing, contextmanager

from .independence import REPORTS, analyze, validate_lineage
from .reconciliation import (DETAILS, TRANSITIONS, Conflict, review, task,
                             validate_dissent, validate_transition)

ROLES = ("Acquire", "Analyze", "Audit")
FIELDS = {
    **TRANSITIONS,
    "challenge": {"role"},
    "evidence": {"source", "target"},
    "revision": {"source", "target"},
    "dissent": {"target", "revisit"},
    "response": {"target"},
    "decision": {"target"},
    "probe": {"target", "outcomes"},
}


@contextmanager
def transaction(path, write=False):
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def provision(path, name, kind, rotate=False):
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", name) or kind not in ("human", "ai"):
        raise ValueError("Use a lowercase member ID and human or ai.")
    token = secrets.token_urlsafe(32)
    with transaction(path, True) as db:
        db.execute("CREATE TABLE IF NOT EXISTS members(name TEXT PRIMARY KEY, kind TEXT, key TEXT UNIQUE)")
        db.execute("""CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY, author TEXT, request TEXT, payload TEXT,
            created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(author,request))""")
        if rotate:
            if not db.execute("UPDATE members SET key=? WHERE name=? AND kind=?",
                              (digest(token), name, kind)).rowcount:
                raise ValueError("No matching member.")
        else:
            try:
                db.execute("INSERT INTO members VALUES (?,?,?)", (name, kind, digest(token)))
            except sqlite3.IntegrityError:
                raise Conflict("Member already exists. Rotate explicitly.") from None
    return token


def identity(db, token):
    member = db.execute("SELECT name,kind FROM members WHERE key=?", (digest(token),)).fetchone()
    if not member:
        raise PermissionError("Membership required.")
    return member


def events(db):
    return [dict(json.loads(body), id=i, author=name, created=stamp)
            for i, name, stamp, body in db.execute("SELECT id,author,created,payload FROM events ORDER BY id")]


def profiles(history):
    # A corrected assessment replaces the score, never the original record.
    latest = {e["target"]: e for e in history if e["type"] == "probe"}
    results = {}
    for task, probe in latest.items():
        role = history[task-1]["role"]
        for item in probe["outcomes"]:
            author = history[item["ref"]-1]["author"]
            stats = results.setdefault((role, author), dict(role=role, member=author, passed=0, probes=[]))
            stats["probes"].append(probe["id"])
            stats["passed"] += item["pass"]
    for row in results.values():
        n = len(row["probes"])
        mean = (row["passed"] + 1) / (n + 2)
        row.update(n=n, mean=mean, sd=math.sqrt(mean * (1-mean) / (n+3)))
    return sorted(results.values(), key=lambda r: (r["role"], -r["mean"], r["member"]))


def snapshot(path, token, known=None):
    with transaction(path) as db:
        name, kind = identity(db, token)
        members = dict(db.execute("SELECT name,kind FROM members ORDER BY name"))
        version = db.execute("SELECT coalesce(max(id),0) FROM events").fetchone()[0]
        tag = f'"{name}-{len(members)}-{version}"'
        if known == tag:
            return tag, None
        history = events(db)
        superseded = {e["target"] for e in history if e["type"] == "revision"}
        cases = list(review(history).values())
        return tag, dict(format="PARALLAX-013/v1", independence=analyze(history), me=name, kind=kind, version=version,
                         objections=cases,
                         members=members, events=history, profiles=profiles(history),
                         evidence=[e["id"] for e in history if e["type"] in ("evidence", "revision")
                                   and e["id"] not in superseded],
                         dissent=[e["id"] for e in history if e["type"] == "dissent"])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(payload, name, kind, history):
    action = payload.get("type")
    require(isinstance(action, str) and action in FIELDS, "Invalid event type.")
    required = FIELDS[action] | {"type", "text", "seen"}
    if action in TRANSITIONS:
        required = required | {"target"}
    optional = DETAILS if action == "dissent" else set()
    if action in REPORTS:
        optional = {"lineage"}
    require(required <= set(payload) <= required | optional, "Invalid event fields.")
    seen = payload["seen"]
    require(type(seen) is int and 0 <= seen <= len(history), "Invalid snapshot version.")
    for key in ("text", "source", "revisit", "scope", "correction"):
        if key in payload:
            value = payload[key]
            require(isinstance(value, str) and value.strip() and len(value) <= 2000,
                    f"Provide 1–2000 characters for {key}.")
    if action in ("decision", "probe"):
        if kind != "human":
            raise PermissionError("Only a human may record a decision or matched assessment.")
        if seen != len(history):
            raise Conflict("New contributions arrived. Read them before committing.")
    if action in TRANSITIONS and seen != len(history):
        raise Conflict("Review the current record before changing an objection.")
    if action == "challenge":
        require(payload["role"] in ROLES, "Choose Acquire, Analyze or Audit.")
        return

    def lookup(ref):
        require(type(ref) is int and 0 < ref <= seen, "Reference must be in the observed snapshot.")
        return history[ref-1]

    target = payload["target"]
    parent = lookup(target)
    if action == "dissent":
        return validate_dissent(payload, parent, history, lookup)
    if action in TRANSITIONS:
        return validate_transition(payload, parent, history, lookup, name, kind)
    if action in ("evidence", "decision", "probe"):
        require(parent["type"] == "challenge", "Select a challenge.")
    if action == "revision":
        require(parent["type"] in ("evidence", "revision") and parent["author"] == name,
                "Revise only your own evidence.")
        if any(e["type"] == "revision" and e["target"] == target for e in history):
            raise Conflict("Already revised. Select the latest version.")
    if "lineage" in payload:
        validate_lineage(payload["lineage"], task(history, parent), history, lookup)
    if action != "probe":
        return
    outcomes = payload["outcomes"]
    require(isinstance(outcomes, list) and 2 <= len(outcomes) <= 32, "Score 2–32 matched submissions.")
    authors = set()
    for item in outcomes:
        require(isinstance(item, dict) and set(item) == {"ref", "pass"} and type(item["pass"]) is bool,
                "Each assessment needs a submission ID and boolean pass.")
        answer = lookup(item["ref"])
        while answer["type"] == "revision":
            answer = lookup(answer["target"])
        require(answer["type"] == "evidence" and answer["target"] == target,
                "Compare submissions for the same challenge.")
        author = answer["author"]
        require(author != name and author not in authors, "Use distinct participants other than the reviewer.")
        authors.add(author)
    prior = [e for e in history if e["type"] == "probe" and e["target"] == target]
    if prior:
        original = prior[0]
        require(original["author"] == name and
                {lookup(o["ref"])["author"] for o in original["outcomes"]} == authors,
                "Corrections require the original reviewer and cohort.")


def append(path, token, envelope):
    require(isinstance(envelope, dict) and set(envelope) == {"request", "event"}, "Expected request and event.")
    key, payload = envelope["request"], envelope["event"]
    require(isinstance(key, str) and re.fullmatch(r"[a-zA-Z0-9_.-]{1,96}", key)
            and isinstance(payload, dict), "Invalid request ID or event.")
    body = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False)
    body.encode("utf-8")
    with transaction(path, True) as db:
        name, kind = identity(db, token)
        previous = db.execute("SELECT id,payload FROM events WHERE author=? AND request=?", (name, key)).fetchone()
        if previous:
            if previous[1] != body:
                raise Conflict("That request ID already identifies a different event.")
            return dict(id=previous[0], replay=True)
        validate(payload, name, kind, events(db))
        cursor = db.execute("INSERT INTO events(author,request,payload) VALUES (?,?,?)", (name, key, body))
        return dict(id=cursor.lastrowid, replay=False)
