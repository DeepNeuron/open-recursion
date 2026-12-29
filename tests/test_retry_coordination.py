"""Independent failure cases for the two-store retry example."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from threading import Barrier

import pytest

from playground.parallax.live import retry_atomic as local
from playground.parallax.live.retry_coordination import (
    Request, check_coordination, finish, initialize, pending, receive, reserve,
)


def connect(path):
    return sqlite3.connect(path, isolation_level=None, timeout=10)


@pytest.fixture
def stores(tmp_path):
    with closing(connect(tmp_path / "authority")) as a, closing(connect(tmp_path / "receiver")) as b:
        initialize(a, b)
        for task in ("A", "B"):
            a.execute("INSERT INTO heads VALUES (?, 'first', 0, ?)",
                      (task, local.Checkpoint(None, local.FAILED).dump()))
        yield a, b, Request("op", local.read(a, "A"), 2)


def meter(b):
    return b.execute("SELECT units FROM meter").fetchone()[0]


def compete(a, task="A"):
    return local.compare_and_apply(a, task, local.read(a, task), "record", local.PARTIAL)


def test_orders():
    assert check_coordination() == (30, 19, 5)


def test_commit_before_reservation_and_recreated_task(stores):
    a, b, req = stores
    assert compete(a)
    assert reserve(a, req) == "conflict"
    a.execute("UPDATE heads SET revision = 0, generation = 'second', payload = ? WHERE task = 'A'",
              (req.expected.state.dump(),))
    assert reserve(a, req) == "conflict"
    assert pending(a) == [] and meter(b) == 0


def test_identical_state_at_new_revision_and_same_revision_with_wrong_content(stores):
    a, _, req = stores
    wrong = replace(req.expected, state=local.Checkpoint(None, local.COMPLETED))
    assert reserve(a, replace(req, expected=wrong)) == "conflict"
    assert local.compare_and_apply(a, "A", req.expected, "retry", local.Outcome("FAILED", 0))
    assert local.read(a, "A").state == req.expected.state
    assert reserve(a, req) == "conflict"
    assert pending(a) == []


def test_hold_only_blocks_conflicts_and_survives_lost_replies(stores, tmp_path):
    a, b, req = stores
    assert reserve(a, req) == reserve(a, req) == "pending"
    assert reserve(a, replace(req, key="other")) == "busy"
    assert not compete(a) and compete(a, "B")
    a.execute("DELETE FROM heads WHERE task = 'A'")
    assert local.read(a, "A") == req.expected
    # Lose both the in-memory dispatch and the response after the receiver commits.
    a.close()
    with closing(connect(tmp_path / "authority")) as recovered:
        msg, = pending(recovered)
        assert msg == req
        assert receive(b, msg) == "applied"
        b.close()
        assert not compete(recovered)
        with closing(connect(tmp_path / "receiver")) as sink:
            again, = pending(recovered)
            assert receive(sink, again) == "replay"
            assert finish(recovered, sink, again)
            assert not finish(recovered, sink, again)
            assert reserve(recovered, req) == "done"
            assert pending(recovered) == []
            assert local.read(recovered, "A").state == local.Checkpoint(
                None, local.Outcome("COMPLETED", 3))
            assert compete(recovered)
            assert receive(sink, msg) == "replay" and meter(sink) == 2


def test_replacement_and_renaming_another_row_cannot_evict_the_hold(stores):
    a, _, req = stores
    assert reserve(a, req) == "pending"
    a.execute("INSERT OR REPLACE INTO heads VALUES ('A','next',0,?)",
              (local.Checkpoint(None, local.COMPLETED).dump(),))
    assert local.read(a, "A") == req.expected
    a.execute("UPDATE heads SET task = 'C' WHERE task = 'A'")
    assert local.read(a, "A") == req.expected and local.read(a, "C") is None
    a.execute("UPDATE OR REPLACE heads SET task = 'A', generation = 'next' WHERE task = 'B'")
    assert local.read(a, "A") == req.expected and local.read(a, "B") is not None


def test_simultaneous_reservations_for_one_task(stores, tmp_path):
    a, _, req = stores
    gate = Barrier(2, timeout=10)

    def attempt(key):
        with closing(connect(tmp_path / "authority")) as src:
            gate.wait()
            return reserve(src, replace(req, key=key))

    keys = ["first", "second"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, keys))
    assert sorted(results) == ["busy", "pending"]
    assert pending(a) == [replace(req, key=keys[results.index("pending")])]


def test_same_id_requires_same_task_lifetime_revision_state_and_action(stores):
    a, b, req = stores
    assert reserve(a, req) == "pending"
    msg, = pending(a)
    assert receive(b, msg) == "applied"
    s = msg.expected
    for wrong in (replace(msg, units=3), replace(msg, expected=local.read(a, "B")),
                  replace(msg, expected=replace(s, generation="second")),
                  replace(msg, expected=replace(s, revision=1)),
                  replace(msg, expected=replace(s, state=local.Checkpoint(None, local.PARTIAL)))):
        assert reserve(a, wrong) == "conflict"
        assert receive(b, wrong) == "conflict"
        assert not finish(a, b, wrong)
    assert pending(a) == [req] and meter(b) == 2
    assert finish(a, b, msg)
    assert reserve(a, replace(req, units=3)) == "conflict"


def test_no_early_publication_or_uncommitted_acknowledgment(stores):
    a, b, req = stores
    a.execute("BEGIN")
    with pytest.raises(ValueError):
        pending(a)
    with pytest.raises(ValueError):
        reserve(a, req)
    a.rollback()
    assert reserve(a, req) == "pending"
    assert not finish(a, b, req)
    b.execute("BEGIN")
    b.execute("INSERT INTO receipts VALUES (?, ?, 'applied')", (req.key, req.body()))
    with pytest.raises(ValueError):
        finish(a, b, req)
    b.rollback()
    assert pending(a) == [req] and not compete(a)


def test_failure_between_effect_and_receipt_rolls_back_both(stores):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    b.execute("""CREATE TRIGGER fail BEFORE INSERT ON receipts
                 BEGIN SELECT RAISE(ABORT, 'receipt failed'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="receipt failed"):
        receive(b, msg)
    assert meter(b) == 0 and not finish(a, b, msg)
    b.execute("DROP TRIGGER fail")
    assert receive(b, msg) == "applied" and meter(b) == 2


def test_failure_between_release_and_advance_keeps_hold(stores):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    receive(b, msg)
    a.execute("""CREATE TRIGGER fail BEFORE UPDATE ON heads
                 BEGIN SELECT RAISE(ABORT, 'advance failed'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="advance failed"):
        finish(a, b, msg)
    a.execute("DROP TRIGGER fail")
    assert pending(a) == [req] and not compete(a)
    assert receive(b, msg) == "replay" and finish(a, b, msg)
    assert meter(b) == 2


def test_concurrent_duplicate_delivery_and_settlement(stores, tmp_path):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    gate = Barrier(2, timeout=10)

    def deliver(_):
        with closing(connect(tmp_path / "authority")) as src, closing(connect(tmp_path / "receiver")) as dst:
            gate.wait()
            result = receive(dst, msg)
            gate.wait()
            return result, finish(src, dst, msg)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(deliver, range(2)))
    assert sorted(status for status, _ in results) == ["applied", "replay"]
    assert sum(done for _, done in results) == 1
    assert meter(b) == 2 and local.read(a, "A").revision == 1


def test_timeout_release_allows_a_delayed_first_effect_on_the_wrong_state(stores):
    a, b, req = stores
    reserve(a, req)
    delayed, = pending(a)
    assert not finish(a, b, req) and not compete(a)
    # Deliberately broken policy. A timeout cannot distinguish loss from delay.
    a.execute("DELETE FROM intents")
    assert compete(a) and local.read(a, "A") != delayed.expected
    assert receive(b, delayed) == "applied" and meter(b) == 2


def test_forgetting_receipt_reopens_a_completed_operation(stores):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    assert receive(b, msg) == "applied" and finish(a, b, msg)
    b.execute("DELETE FROM receipts")
    assert receive(b, msg) == "applied" and meter(b) == 4


def test_split_commits_leave_no_safe_blind_retry_rule(stores):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    # Match even the receiver total. In one world an unrelated operation
    # supplied the units. In the other this operation did, but lost its receipt.
    observations = []
    executions = []
    for first_key in ("background", msg.key):
        b.execute("DELETE FROM receipts")
        b.execute("UPDATE meter SET units = 0")
        # The observer sees who spent the units. Neither store keeps that fact.
        trace = []
        b.execute("UPDATE meter SET units = units + ?", (msg.units,))
        trace.append(first_key)
        observations.append((pending(a), finish(a, b, msg), meter(b)))
        if receive(b, msg) == "applied":
            trace.append(msg.key)
        assert meter(b) == 4
        executions.append(trace.count(msg.key))
    assert observations[0] == observations[1] == ([req], False, 2)
    assert executions == [1, 2]


def test_receipt_first_can_suppress_the_only_effect(stores):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    b.execute("INSERT INTO receipts VALUES (?, ?, 'applied')", (msg.key, msg.body()))
    assert receive(b, msg) == "replay" and finish(a, b, msg)
    assert meter(b) == 0


def test_no_progress_without_delivery_and_no_room_to_advance(stores):
    a, b, req = stores
    a.execute("UPDATE heads SET revision = ? WHERE task = 'B'", (2**63 - 1,))
    assert reserve(a, replace(req, expected=local.read(a, "B"))) == "conflict"
    assert reserve(a, req) == "pending"
    for _ in range(4):
        assert not finish(a, b, req) and not compete(a)
    assert pending(a) == [req] and meter(b) == 0


@pytest.mark.parametrize("defect", [
    "BEFORE UPDATE ON meter BEGIN SELECT RAISE(IGNORE); END",
    "BEFORE INSERT ON receipts BEGIN SELECT RAISE(IGNORE); END",
    "AFTER INSERT ON receipts BEGIN DELETE FROM receipts WHERE id = NEW.id; END",
    "AFTER INSERT ON receipts BEGIN UPDATE receipts SET body = 'other' WHERE id = NEW.id; END",
    "AFTER INSERT ON receipts BEGIN UPDATE meter SET units = units + 1; END",
])
def test_receiver_checks_both_results_before_commit(stores, defect):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    b.execute("UPDATE meter SET units = 7")
    b.execute("CREATE TRIGGER fault " + defect)
    for _ in range(2):
        with pytest.raises(sqlite3.IntegrityError):
            receive(b, msg)
        assert meter(b) == 7
        assert b.execute("SELECT * FROM receipts").fetchall() == []
        assert not finish(a, b, msg) and not compete(a)
    b.execute("DROP TRIGGER fault")
    assert receive(b, msg) == "applied"
    assert receive(b, msg) == "replay" and meter(b) == 9
    assert finish(a, b, msg)


@pytest.mark.parametrize("damage", ["DELETE FROM meter", "INSERT INTO meter VALUES (7)"])
def test_missing_or_ambiguous_effect_target_cannot_produce_a_receipt(stores, damage):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    b.execute(damage)
    before = b.execute("SELECT * FROM meter").fetchall()
    with pytest.raises(sqlite3.IntegrityError):
        receive(b, msg)
    assert b.execute("SELECT * FROM meter").fetchall() == before
    assert not finish(a, b, msg) and pending(a) == [req]


@pytest.mark.parametrize("defect", [
    "BEFORE INSERT ON intents BEGIN SELECT RAISE(IGNORE); END",
    "AFTER INSERT ON intents BEGIN UPDATE intents SET task = 'B' WHERE id = NEW.id; END",
    "AFTER INSERT ON intents BEGIN UPDATE intents SET status = 'done' WHERE id = NEW.id; END",
])
def test_skipped_or_misdirected_reservation_does_not_publish(stores, defect):
    a, _, req = stores
    a.execute("CREATE TRIGGER fault " + defect)
    with pytest.raises(sqlite3.IntegrityError):
        reserve(a, req)
    assert a.execute("SELECT * FROM intents").fetchall() == []
    assert local.read(a, "A") == req.expected
    a.execute("DROP TRIGGER fault")
    assert reserve(a, req) == "pending" and not compete(a)


@pytest.mark.parametrize("defect", [
    "BEFORE UPDATE ON intents BEGIN SELECT RAISE(IGNORE); END",
    "AFTER UPDATE ON heads BEGIN DELETE FROM intents WHERE task = NEW.task; END",
    "AFTER UPDATE ON heads WHEN NEW.revision > 0 "
    "BEGIN UPDATE heads SET revision = 0 WHERE task = NEW.task; END",
])
def test_settlement_checks_both_results_and_preserves_retryability(stores, defect):
    a, b, req = stores
    reserve(a, req)
    msg, = pending(a)
    assert receive(b, msg) == "applied"
    a.execute("CREATE TRIGGER fault " + defect)
    with pytest.raises(sqlite3.IntegrityError):
        finish(a, b, msg)
    a.execute("DROP TRIGGER fault")
    assert pending(a) == [req] and local.read(a, "A") == req.expected
    assert not compete(a)
    assert receive(b, msg) == "replay" and finish(a, b, msg)
    assert not finish(a, b, msg) and meter(b) == 2


def test_change_count_result_rows_and_unrelated_commits(stores):
    a, b, req = stores
    for db in (a, b):
        db.execute("PRAGMA count_changes = ON")
    other = replace(req, key="other", expected=local.read(a, "B"), units=5)
    for intent in (req, other):
        assert reserve(a, intent) == "pending"
    for msg in pending(a):
        assert receive(b, msg) == "applied"
    assert finish(a, b, other)
    assert receive(b, req) == "replay" and finish(a, b, req)
    assert meter(b) == 7 and pending(a) == []
