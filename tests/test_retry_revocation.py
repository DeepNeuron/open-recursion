"""Revocation safety, progress assumptions and explicit counterexamples."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from threading import Barrier

import pytest

from playground.parallax.live import retry_atomic as local
from playground.parallax.live.retry_coordination import (
    Request, cancel, cancellations, confirm_revocation, finish, initialize, pending,
    receive, request_cancel, reserve,
)
from playground.parallax.live.retry_revocation import check_revocation


def connect(path):
    return sqlite3.connect(path, isolation_level=None, timeout=10)


@pytest.fixture
def stores(tmp_path):
    with closing(connect(tmp_path / "source")) as a, closing(connect(tmp_path / "sink")) as b:
        initialize(a, b)
        for task in ("A", "B"):
            a.execute("INSERT INTO heads VALUES (?, 'first', 0, ?)",
                      (task, local.Checkpoint(None, local.FAILED).dump()))
        reserve(a, Request("id", local.read(a, "A"), 2))
        msg, = pending(a)
        yield a, b, msg


def meter(b):
    return b.execute("SELECT units FROM meter").fetchone()[0]


def write(a, task="A"):
    return local.compare_and_apply(a, task, local.read(a, task), "record", local.PARTIAL)


def test_all_delivery_orders():
    assert check_revocation() == (630, 315, 330, 42)


def test_request_retains_hold_and_stops_execution_dispatch(stores):
    a, b, msg = stores
    assert request_cancel(a, msg) == request_cancel(a, msg) == "cancelling"
    assert pending(a) == [] and cancellations(a) == [msg]
    assert reserve(a, msg) == "cancelling"
    assert reserve(a, replace(msg, key="other")) == "busy"
    assert not confirm_revocation(a, b, msg)
    assert not write(a) and write(a, "B")
    a.execute("DELETE FROM heads WHERE task = 'A'")
    a.execute("INSERT OR REPLACE INTO heads VALUES ('A', 'new', 0, ?)",
              (msg.expected.state.dump(),))
    a.execute("UPDATE OR REPLACE heads SET task = 'A' WHERE task = 'B'")
    assert local.read(a, "A") == msg.expected and local.read(a, "B") is not None


def test_restart_after_request_and_after_lost_revocation_receipt(stores, tmp_path):
    a, b, delayed = stores
    request_cancel(a, delayed)
    a.close()
    with closing(connect(tmp_path / "source")) as src:
        msg, = cancellations(src)
        assert cancel(b, msg) == "revoked"
        b.close()
        assert not write(src)
        with closing(connect(tmp_path / "sink")) as dst:
            assert cancel(dst, msg) == "revoked"
            assert not finish(src, dst, msg)
            assert confirm_revocation(src, dst, msg)
            assert not confirm_revocation(src, dst, msg)
            assert request_cancel(src, msg) == reserve(src, msg) == "revoked"
            assert local.read(src, "A") == replace(msg.expected, revision=1)
            assert reserve(src, replace(msg, key="fresh")) == "conflict"
            assert write(src)
            assert receive(dst, delayed) == "revoked" and meter(dst) == 0


def test_effect_wins_even_when_caller_never_saw_response(stores):
    a, b, msg = stores
    assert receive(b, msg) == "applied"
    assert request_cancel(a, msg) == "cancelling"
    assert cancel(b, msg) == "too late"
    assert not confirm_revocation(a, b, msg) and not write(a)
    assert finish(a, b, msg)
    assert request_cancel(a, msg) == "done"
    assert cancel(b, msg) == "too late" and receive(b, msg) == "replay"
    assert meter(b) == 2 and local.read(a, "A").state.total() == local.Outcome("COMPLETED", 3)


def test_concurrent_first_commit_decides(stores, tmp_path):
    a, b, msg = stores
    request_cancel(a, msg)
    gate = Barrier(2, timeout=10)

    def race(operation):
        with closing(connect(tmp_path / "sink")) as sink:
            gate.wait()
            return operation(sink, msg)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = tuple(pool.map(race, (receive, cancel)))
    assert results in (("applied", "too late"), ("revoked", "revoked"))
    executed = results[0] == "applied"
    assert meter(b) == 2 * executed
    assert finish(a, b, msg) == executed
    assert confirm_revocation(a, b, msg) != executed
    assert local.read(a, "A").revision == 1


def test_cancel_cannot_cross_operation_body_or_lifetime(stores):
    a, b, msg = stores
    assert request_cancel(a, replace(msg, key="absent")) == "conflict"
    request_cancel(a, msg)
    assert cancel(b, msg) == "revoked"
    for wrong in (replace(msg, units=7), replace(msg, expected=local.read(a, "B")),
                  replace(msg, expected=replace(msg.expected, generation="other")),
                  replace(msg, expected=replace(msg.expected, revision=1))):
        assert request_cancel(a, wrong) == "conflict"
        assert cancel(b, wrong) == receive(b, wrong) == "conflict"
        assert not confirm_revocation(a, b, wrong)
    assert not write(a) and meter(b) == 0


def test_no_cancellation_without_an_authority_request(stores):
    a, b, msg = stores
    # Inject an unsolicited receipt outside the trusted dispatch model.
    b.execute("INSERT INTO receipts VALUES (?, ?, 'revoked')", (msg.key, msg.body()))
    assert not confirm_revocation(a, b, msg)
    assert not finish(a, b, msg) and not write(a)


@pytest.mark.parametrize("fault", [
    "BEFORE INSERT ON receipts BEGIN SELECT RAISE(IGNORE); END",
    "AFTER INSERT ON receipts BEGIN UPDATE receipts SET decision = 'applied'; END",
    "AFTER INSERT ON receipts BEGIN UPDATE meter SET units = 1; END",
])
def test_silent_receipt_fault_cannot_authorize_release(stores, fault):
    a, b, msg = stores
    request_cancel(a, msg)
    b.execute("CREATE TRIGGER fault " + fault)
    with pytest.raises(sqlite3.IntegrityError):
        cancel(b, msg)
    assert meter(b) == 0 and not confirm_revocation(a, b, msg)
    assert not write(a)
    b.execute("DROP TRIGGER fault")
    assert receive(b, msg) == "applied" and cancel(b, msg) == "too late"


def test_failed_request_and_failed_release_are_recoverable(stores):
    a, b, msg = stores
    a.execute("CREATE TRIGGER skip BEFORE UPDATE ON intents BEGIN SELECT RAISE(IGNORE); END")
    with pytest.raises(sqlite3.IntegrityError):
        request_cancel(a, msg)
    assert pending(a) == [msg] and cancellations(a) == []
    a.execute("DROP TRIGGER skip")
    request_cancel(a, msg)
    cancel(b, msg)
    a.execute("CREATE TRIGGER skip BEFORE UPDATE ON heads BEGIN SELECT RAISE(IGNORE); END")
    with pytest.raises(sqlite3.IntegrityError):
        confirm_revocation(a, b, msg)
    a.execute("DROP TRIGGER skip")
    assert cancellations(a) == [msg] and not write(a)
    assert receive(b, msg) == "revoked"
    assert confirm_revocation(a, b, msg)


def test_partition_hides_opposite_outcomes_and_undecided_delivery(stores):
    a, b, msg = stores
    request_cancel(a, msg)
    # The same authority sees no reply from three possible receiver histories.
    views = []
    for event in (None, receive, cancel):
        with closing(connect(":memory:")) as sink:
            b.backup(sink)
            if event:
                event(sink, msg)
            for _ in range(4):
                assert not write(a)
            views.append((local.read(a, "A"), pending(a), cancellations(a)))
            assert meter(sink) == (2 if event == receive else 0)
    assert views == [(msg.expected, [], [msg])] * 3
    # A timeout is unsafe in the undecided history. A delayed first copy can win.
    a.execute("DELETE FROM intents")
    assert write(a) and receive(b, msg) == "applied"
    assert local.read(a, "A") != msg.expected


def test_forgetting_revocation_reopens_a_delayed_first_delivery(stores):
    a, b, msg = stores
    request_cancel(a, msg)
    cancel(b, msg)
    assert confirm_revocation(a, b, msg) and write(a)
    assert receive(b, msg) == "revoked"
    b.execute("DELETE FROM receipts")
    assert receive(b, msg) == "applied" and meter(b) == 2
