"""Real loopback clients, competing writes and durable restart. No live provider needed."""
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.client import HTTPConnection

import pytest

from playground.parallax.live.__main__ import server
from playground.parallax.live.ledger import provision


@contextmanager
def running(db):
    with server(db) as coordinator:
        thread = threading.Thread(target=coordinator.serve_forever, args=(.02,), daemon=True)
        thread.start()
        try:
            yield coordinator.server_port
        finally:
            coordinator.shutdown()
            thread.join()


def request(port, token, body=None, tag=None, expected=200):
    client = HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    if tag:
        headers["If-None-Match"] = tag
    try:
        if body is None:
            client.request("GET", "/v1/state", headers=headers)
        else:
            client.request("POST", "/v1/events", json.dumps(body), headers)
        res = client.getresponse()
        data = res.read()
        assert res.status in (expected if isinstance(expected, tuple) else (expected,)), data
        return json.loads(data) if data else None, res.getheader("ETag")
    finally:
        client.close()


@pytest.fixture()
def room(tmp_path):
    db = tmp_path / "room.sqlite3"
    keys = [provision(db, name, kind) for name, kind in
            [("reviewer", "human"), ("a", "ai"), ("b", "human")]]
    with running(db) as port:
        yield port, keys


def event(action, seen, text="fixture", key="trial", **fields):
    return dict(request=key, event=dict(type=action, seen=seen, text=text, **fields))


def test_concurrent_retry_and_restart(tmp_path):
    path = tmp_path / "team.sqlite3"
    a, b = provision(path, "editor", "human"), provision(path, "critic", "ai")
    with running(path) as port:
        _, tag = request(port, b)
        request(port, b, tag=tag, expected=304)
        request(port, a, event("challenge", 0, role="Audit"))
        msg = event("dissent", 1, target=1, revisit="a replication")
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda _: request(port, b, msg)[0], range(10)))
        assert sum(not r["replay"] for r in results) == 1
        assert all(r["id"] == 2 for r in results)
        request(port, b, event("response", 2, target=1), expected=409)
        request(port, a, event("decision", 1, target=1, key="early"), expected=409)
        request(port, a, event("decision", 2, target=1, key="later"))
        request(port, b, event("dissent", 1, target=1, revisit="new trial", key="late"))
        before, new_tag = request(port, a)
        assert before["dissent"] == [2, 4] and before["events"][3]["seen"] == 1
        assert new_tag != tag and a not in str(before) and b not in str(before)
    with running(path) as port:
        assert request(port, a)[0] == before
        assert request(port, b, msg)[0]["replay"]
        replacement = provision(path, "critic", "ai", rotate=True)
        request(port, b, expected=403)
        assert request(port, replacement)[0]["events"] == before["events"]


def test_fresh_reads_revisions_and_no_lost_writes(room):
    port, (h, a, b) = room
    request(port, h, event("challenge", 0, role="Analyze"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        bodies = [event("evidence", 1, target=1, source="record A") for _ in (a, b)]
        ids = list(pool.map(lambda key, msg: request(port, key, msg)[0]["id"], (a, b), bodies))
    assert set(ids) == {2, 3}
    rev = event("revision", 3, target=ids[0], source="record B", key="update")
    request(port, b, rev, expected=400)
    request(port, a, rev)
    request(port, a, dict(rev, request="fork"), expected=409)
    state, _ = request(port, b)
    assert state["evidence"] == [ids[1], 4]
    assert state["events"][ids[0]-1]["source"] == "record A"


def test_review_is_matched_and_correctable(room):
    port, (h, a, b) = room
    request(port, h, event("challenge", 0, role="Acquire"))
    for token in (a, b):
        request(port, token, event("evidence", 1, target=1, source="A"))
    scores = [{"ref": 2, "pass": True}, {"ref": 3, "pass": False}]
    assessment = event("probe", 3, key="grade", target=1, outcomes=scores)
    request(port, a, assessment, expected=403)
    request(port, b, assessment, expected=400)
    request(port, h, event("probe", 3, key="repeat", target=1, outcomes=scores[:1]*2), expected=400)
    assert request(port, h)[0]["profiles"] == []
    request(port, h, assessment)
    profiles = request(port, a)[0]["profiles"]
    assert profiles[0]["mean"] == pytest.approx(2/3)
    assert profiles[1]["sd"] > 0
    request(port, h, event("probe", 4, key="fix", target=1, outcomes=[scores[0], {"ref": 3, "pass": True}]))
    state, _ = request(port, b)
    assert all(p["n"] == 1 and p["passed"] == 1 and p["probes"] == [5] for p in state["profiles"])
    assert not state["events"][3]["outcomes"][1]["pass"]
    request(port, h, event("challenge", 5, key="another", role="Audit"))
    request(port, h, event("probe", 6, key="wrong", target=6, outcomes=scores), expected=400)


def test_reject_bad_inputs(room):
    port, (h, a, b) = room
    request(port, "unknown", expected=403)
    request(port, h, event("challenge", 0, role="Audit"))
    request(port, a, event("decision", 1, target=1), expected=403)
    for msg in (event("response", 1, target=True), event("dissent", 1, target=1, revisit=" "),
                event("evidence", 1, target=1, source="a", author="reviewer"),
                event("dissent", 0, target=1, revisit="new data"), event("response", 2, target=1),
                event("response", 1, target=1, text="x"*2100)):
        request(port, b, msg, expected=400)
    assert request(port, h)[0]["version"] == 1


def test_retry_usage_unknown_is_distinct_from_empty_measurement():
    from playground.parallax.live.check_retry import assess

    first = {"op": "apply", "task_id": "B", "idempotency_key": "K"}
    retry = dict(first, op="retry", usage={"search": 1})
    known = assess([dict(first, usage={}), retry], history_available=True)
    missing = assess([first, retry], history_available=True)
    assert known["reported"] == missing["reported"] == {"search": 1}
    assert known["unreported"] == 0 and missing["unreported"] == 1
    assert missing["interpretation"] == "lower bound" and missing["attempts"] == 2
    assert assess([retry, retry])["reported"]["search"] == 2


def test_retry_history_grades_travel_with_each_total(capsys):
    from playground.parallax.live.check_retry import check_controls

    check_controls()
    assert capsys.readouterr().out.splitlines() == [
        "usage-history-complete-exact | searches: exactly 1 | history: complete | "
        "attempts: 2 | missing reports: 0",
        "usage-crashed-attempt-counted | searches: at least 1 | history: crashed-attempt-recorded | "
        "attempts: 2 | missing reports: 1",
        "usage-history-unavailable-unknown | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-wrong-task | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-wrong-task-nonzero | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-same-task-nonzero | searches: exactly 8 | history: complete | "
        "attempts: 2 | missing reports: 0",
        "usage-history-reused-key-zero | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-reused-key-nonzero | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-reused-key-crash | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-key-only | searches: at least 1 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
        "usage-history-reused-key-middle | searches: at least 3 | history: unavailable | "
        "attempts: unknown | missing reports: unknown",
    ]


@pytest.mark.parametrize("searches", [0, 7])
def test_retry_key_swap_excludes_other_tasks_usage(searches):
    from playground.parallax.live.check_retry import assess

    first = {"op": "apply", "task_id": "B", "idempotency_key": "A",
             "usage": {"search": searches} if searches else {}}
    retry = dict(first, op="retry", usage={"search": 1})
    paired = assess([first, retry], history_available=True)
    assert paired["reported"] == {"search": searches + 1}
    assert paired["interpretation"] == "exact"

    swapped = dict(retry, idempotency_key="B")
    assert assess([first, swapped], history_available=True) == assess([swapped])


@pytest.mark.parametrize("foreign_field", ["task_id", "idempotency_key"])
def test_retry_checks_every_attempt_and_every_unit(foreign_field):
    from playground.parallax.live.check_retry import assess

    steps = [
        {"op": "apply", "task_id": "B", "idempotency_key": "K", "usage": {"search": 2}},
        {"op": "retry", "task_id": "B", "idempotency_key": "K", "usage": {"tokens": 300, "search": 7}},
        {"op": "retry", "task_id": "B", "idempotency_key": "K", "usage": {"search": 1}},
    ]
    steps[1][foreign_field] = "A"
    for available in (True, False):
        row = assess(steps, history_available=available)
        assert row["reported"] == {"search": 3}
        assert row["attempts"] is None and row["unreported"] is None
        assert row["interpretation"] == "lower bound"


@pytest.mark.parametrize("field", ["task_id", "idempotency_key"])
def test_retry_missing_or_invalid_identity_cannot_establish_history(field):
    from playground.parallax.live.check_retry import assess

    first = {"op": "apply", "task_id": "B", "idempotency_key": "K", "usage": {"search": 7}}
    retry = dict(first, op="retry", usage={"search": 1})
    for invalid in (None, "", "  ", True, 1, ["B"]):
        bad_first, bad_retry = first.copy(), retry.copy()
        if invalid is None:
            del bad_first[field], bad_retry[field]
        else:
            bad_first[field] = bad_retry[field] = invalid
        for pair in ([first, bad_retry], [bad_first, retry], [bad_first, bad_retry]):
            assert assess(pair, history_available=True) == assess([retry])


def test_retry_key_reuse_only_changes_the_prior_task():
    from playground.parallax.live.check_retry import CONTROLS, assess

    data = json.loads(CONTROLS.read_text(encoding="utf-8"))
    cases = {case["name"]: case["steps"] for case in data["cases"]}
    for name, control in [("zero", "usage-history-complete-exact"),
                          ("nonzero", "usage-history-same-task-nonzero"),
                          ("crash", "usage-crashed-attempt-counted")]:
        first, retry = cases[control]
        collision = cases["usage-history-reused-key-" + name]
        assert collision == [dict(first, task_id="A"), retry]
        assert first["task_id"] == retry["task_id"] != "A"
        assert assess(collision, history_available=True) == assess([retry])


def test_retry_unscoped_examples_are_only_summed_in_upstream_comparison(tmp_path):
    from playground.parallax.live.check_retry import assess, check

    steps = [{"op": "apply", "usage": {"search": 7}}, {"op": "retry", "usage": {"search": 1}}]
    assert assess(steps, history_available=True) == assess(steps[-1:])
    path = tmp_path / "vectors.json"
    case = {"name": "pair", "steps": steps, "result": {"usage": {"search": 8}}}
    path.write_text(json.dumps({"cases": [case]}))
    check(path)
    for step in steps:
        step["idempotency_key"] = "K"
    path.write_text(json.dumps({"cases": [case]}))
    with pytest.raises(ValueError, match="Inspect usage"):
        check(path)


def test_retry_totals_require_explicit_history_and_an_initial_attempt():
    from playground.parallax.live.check_retry import assess

    retry = {"op": "retry", "task_id": "B", "idempotency_key": "K", "usage": {"search": 1}}
    partial = [dict(retry, op="apply", usage={}), retry]
    for row in (assess([retry]), assess([retry], history_available=True),
                assess(partial), assess(partial, history_available=False)):
        assert row["reported"] == {"search": 1} and row["history"] == "unavailable"
        assert row["attempts"] is None and row["unreported"] is None
        assert row["interpretation"] == "lower bound"
    with pytest.raises(ValueError):
        assess(partial, history_available="false")


def disputed(port, keys):
    reviewer, critic, producer = keys
    request(port, reviewer, event("challenge", 0, role="Audit"))
    request(port, producer, event("evidence", 1, target=1, source="Two merge badges"))
    request(port, critic, event("dissent", 2, target=2, revisit="Verify main at a named revision"))
    request(port, producer, event("revision", 3, key="fix", target=2, source="Tree B"))


def test_resolution_reopens_on_exact_supersession_and_survives_restart(tmp_path):
    path = tmp_path / "reconcile.sqlite3"
    keys = [provision(path, name, "human") for name in ("judge", "critic", "author")]
    judge, critic, author = keys
    with running(path) as port:
        disputed(port, keys)
        case = request(port, critic)[0]["objections"][0]
        assert case["severity"] == "unspecified"
        assert case["evidence"] is None and case["correction"] is None
        assert case["status"] == "open"  # Revising disputed work alone settles nothing.
        close = event("resolve", 4, "Verified the file at B", key="review", target=3, basis=4)
        for party in (author, critic):
            request(port, party, close, expected=403)
        request(port, judge, close)
        request(port, critic, event("response", 5, key="note", target=3))
        request(port, judge, event("decision", 6, key="act", target=1))
        state = request(port, judge)[0]
        assert state["objections"][0]["status"] == "resolved"
        assert state["objections"][0]["basis"] == 4
        assert state["dissent"] == [3]
        request(port, author, event("revision", 7, key="new", target=4, source="Tree C"))
        assert request(port, judge, close)[0] == {"id": 5, "replay": True}
        request(port, judge, event("resolve", 8, key="stale", target=3, basis=4), expected=409)
        before = request(port, judge)[0]
        assert before["objections"][0]["status"] == "open"
        assert before["objections"][0]["timeline"] == [3, 5, 6, 8]
        assert before["events"][4]["author"] == "judge"
        assert before["events"][4]["basis"] == 4
    with running(path) as port:
        assert request(port, judge)[0] == before
        request(port, judge, event("resolve", 8, key="again", target=3, basis=8))
        assert request(port, critic)[0]["objections"][0]["timeline"] == [3, 5, 6, 8, 9]


def test_risk_is_a_named_choice_not_a_factual_resolution(room):
    port, keys = room
    judge, critic, author = keys
    disputed(port, keys)
    risk = event("accept_risk", 4, "Can validate later", key="risk", target=3, scope="Local demo only")
    request(port, author, risk, expected=403)
    request(port, judge, event("accept_risk", 4, key="blank", target=3, scope=" "), expected=400)
    request(port, judge, risk)
    state = request(port, judge)[0]
    case = state["objections"][0]
    assert case["status"] == "risk_accepted" and case["basis"] is None
    assert state["events"][case["since"]-1]["author"] == "reviewer"
    request(port, judge, event("resolve", 5, key="also", target=3, basis=4), expected=409)
    request(port, critic, event("reopen", 4, key="old", target=3), expected=409)
    request(port, critic, event("reopen", 5, key="return", target=3))
    request(port, critic, event("reopen", 6, key="twice", target=3), expected=409)
    request(port, judge, event("resolve", 6, key="reuse", target=3, basis=4), expected=409)
    assert request(port, judge)[0]["objections"][0]["timeline"] == [3, 5, 6]


def test_basis_scope_authority_and_freshness(room, tmp_path):
    port, keys = room
    judge, critic, author = keys
    disputed(port, keys)
    bot = provision(tmp_path / "room.sqlite3", "other", "ai")
    request(port, bot, event("resolve", 4, target=3, basis=4), expected=403)
    request(port, bot, event("accept_risk", 4, target=3, scope="demo"), expected=403)
    request(port, judge, event("challenge", 4, key="other", role="Analyze"))
    request(port, author, event("evidence", 5, key="wrong", target=5, source="Other task"))
    request(port, judge, event("evidence", 6, key="self", target=1, source="Own assertion"))
    for basis, code in [(7, 403), (6, 400), (5, 400), (2, 409), (True, 400), (9, 400)]:
        request(port, judge, event("resolve", 7, key="bad", target=3, basis=basis), expected=code)
    request(port, judge, event("resolve", 7, key="none", target=3), expected=400)
    request(port, judge, event("resolve", 7, key="wrong-id", target=4, basis=4), expected=400)
    request(port, judge, event("resolve", 4, key="old", target=3, basis=4), expected=409)
    request(port, judge, event("resolve", 7, key="ok", target=3, basis=4))
    request(port, author, event("revision", 8, key="other", target=6, source="Other change"))
    assert request(port, judge)[0]["objections"][0]["status"] == "resolved"


def test_detailed_dissent_and_competing_settlements(room):
    port, keys = room
    judge, critic, author = keys
    disputed(port, keys)
    note = event("dissent", 4, key="details", target=2, revisit="Retest", severity="high",
                 correction="Cite the exact commit", evidence=4)
    for field, bad in [("evidence", False), ("evidence", 1), ("severity", "fake"), ("correction", "")]:
        request(port, critic, dict(note, event=dict(note["event"], **{field: bad})), expected=400)
    request(port, critic, note)
    request(port, author, event("revision", 5, key="latest", target=4, source="Tree D"))

    def settle(i):
        message = event("resolve", 6, key=f"race{i}", target=5, basis=6)
        return request(port, judge, message, expected=(200, 409))[0]

    with ThreadPoolExecutor(max_workers=2) as pool:
        replies = list(pool.map(settle, range(2)))
        assert sum(r.get("id") == 7 for r in replies) == 1
        assert sum("Review the current record" in r.get("error", "") for r in replies) == 1
    state = request(port, author)[0]
    assert state["version"] == 7
    first, second = state["objections"]
    assert first["status"] == "open" and second["status"] == "resolved"
    assert second["severity"] == "high" and second["evidence"] == 4
    assert second["correction"] == "Cite the exact commit"
