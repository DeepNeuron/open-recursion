"""Point-of-use controls for the local SQLite fixture. No external work is sent."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from threading import Barrier

import pytest

from playground.parallax.live.retry_atomic import (
    Snapshot, check_atomic, compare_and_apply, initialize, read,
)
from playground.parallax.live.retry_restart import Checkpoint
from playground.parallax.live.retry_scope import COMPLETED, FAILED, PARTIAL, Outcome


@pytest.fixture
def db(tmp_path):
    with closing(sqlite3.connect(tmp_path / "heads.db", timeout=0)) as conn:
        initialize(conn)
        with conn:
            for task in ("A", "B"):
                conn.execute("INSERT INTO heads VALUES (?, 'first', 0, ?)",
                             (task, Checkpoint(None, FAILED).dump()))
        yield conn


def test_all_three_writer_interleavings():
    assert check_atomic() == (90, 150, 120, 84)


def test_two_connections_read_the_same_head_and_race(tmp_path, db):
    gate = Barrier(2, timeout=10)

    def compete(outcome):
        with closing(sqlite3.connect(tmp_path / "heads.db", timeout=10)) as conn:
            candidate = read(conn, "A")
            gate.wait()
            return compare_and_apply(conn, "A", candidate, "retry", outcome)

    outcomes = [COMPLETED, PARTIAL]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(compete, outcomes))
    assert sorted(results) == [False, True]
    winner = outcomes[results.index(True)]
    assert read(db, "A") == Snapshot("A", "first", 1, Checkpoint(None, Outcome(winner.status, 2)))


def test_commit_immediately_before_the_write_statement(tmp_path, db):
    original = read(db, "A")

    class InterposedWriter(sqlite3.Connection):
        def execute(self, sql, *args):
            if sql.lstrip().upper().startswith("UPDATE"):
                # Force the precise gap that a separate SELECT and UPDATE leave.
                assert compare_and_apply(db, "A", original, "record", PARTIAL)
            return super().execute(sql, *args)

    with closing(sqlite3.connect(tmp_path / "heads.db", factory=InterposedWriter)) as other:
        assert not compare_and_apply(other, "A", original, "retry", COMPLETED)
    assert read(db, "A") == Snapshot("A", "first", 1, Checkpoint(FAILED, PARTIAL))


def test_separate_check_then_unconditional_write_loses_a_commit(db):
    # Identical tasks. A takes the guarded path and B takes a deliberately broken one.
    failure = Outcome("FAILED", 0)
    for task in ("A", "B"):
        assert compare_and_apply(db, task, read(db, task), "replace", COMPLETED)
        assert compare_and_apply(db, task, read(db, task), "record", failure)
    a, b = read(db, "A"), read(db, "B")
    assert a.state == b.state
    for task, checked in (("A", a), ("B", b)):
        assert compare_and_apply(db, task, checked, "record", failure)
        now = read(db, task)
        assert now.state.total() == checked.state.total()
        assert now.state.latest == checked.state.latest
    winner = read(db, "A")
    assert not compare_and_apply(db, "A", a, "retry", COMPLETED)
    assert read(db, "A") == winner
    with db:
        db.execute("UPDATE heads SET revision = revision + 1, payload = ? WHERE task = 'B'",
                   (b.state.advance("retry", COMPLETED).dump(),))
    assert read(db, "B").state.total() == Outcome("COMPLETED", 2)
    # A new decision to retry the newest failure still leaves the other one open.
    assert winner.state.advance("retry", COMPLETED).total() == Outcome("PARTIAL", 2)


def test_task_generation_revision_and_ordered_content_are_independent_checks(db):
    a, b = read(db, "A"), read(db, "B")
    for wrong in (None, b, replace(a, generation="previous"), replace(a, revision=1),
                  replace(a, state=Checkpoint(None, PARTIAL))):
        assert not compare_and_apply(db, "A", wrong, "retry", COMPLETED)
        assert read(db, "A") == a and read(db, "B") == b
    with pytest.raises(ValueError):
        replace(a, revision=False)
    with pytest.raises(ValueError):
        replace(a, generation="")
    # Recreate the same task ID with the same state and initial revision.
    with db:
        db.execute("UPDATE heads SET generation = 'second' WHERE task = 'A'")
    assert not compare_and_apply(db, "A", a, "retry", COMPLETED)
    assert compare_and_apply(db, "A", read(db, "A"), "retry", COMPLETED)


def test_identical_bytes_after_noop_and_return_to_previous_value(db):
    original = read(db, "A")
    for status in ("FAILED", "COMPLETED", "FAILED"):
        candidate = read(db, "A")
        assert compare_and_apply(db, "A", candidate, "retry", Outcome(status, 0))
        assert not compare_and_apply(db, "A", candidate, "retry", COMPLETED)
    assert read(db, "A") == replace(original, revision=3)
    assert not compare_and_apply(db, "A", original, "retry", COMPLETED)


def test_busy_commit_rolls_back_and_does_not_report_success(db, tmp_path):
    original = read(db, "A")
    with closing(sqlite3.connect(tmp_path / "heads.db")) as reader:
        reader.execute("BEGIN")
        assert read(reader, "A") == original  # shared lock through the writer's commit
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            compare_and_apply(db, "A", original, "retry", COMPLETED)
    assert not db.in_transaction
    assert read(db, "A") == original
    assert compare_and_apply(db, "A", original, "retry", COMPLETED)


def test_cannot_claim_commit_inside_callers_transaction(db):
    original = read(db, "A")
    db.execute("BEGIN")
    with pytest.raises(ValueError):
        compare_and_apply(db, "A", original, "retry", COMPLETED)
    assert db.in_transaction
    db.rollback()
    assert read(db, "A") == original


def test_conflict_is_not_permission_to_retry_the_newest_application(db):
    old = read(db, "A")
    assert compare_and_apply(db, "A", old, "record", PARTIAL)
    assert not compare_and_apply(db, "A", old, "retry", COMPLETED)
    # Blindly refreshing makes the write current, but it changes the target.
    assert compare_and_apply(db, "A", read(db, "A"), "retry", COMPLETED)
    assert read(db, "A").state == Checkpoint(FAILED, Outcome("COMPLETED", 2))


@pytest.mark.parametrize("isolation", ["", None])
def test_finish_statement_before_reporting_the_write(db, isolation):
    db.isolation_level = isolation
    db.execute("PRAGMA count_changes = ON")
    first = read(db, "A")
    assert compare_and_apply(db, "A", first, "retry", COMPLETED)
    assert not compare_and_apply(db, "A", first, "retry", COMPLETED)
    assert read(db, "A").revision == 1


def test_external_effects_can_commit_twice_for_one_successful_local_retry(db):
    # A second store has its own commit boundary. Both workers act before
    # the local comparison, so the loser has already spent a search.
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as external:
        external.execute("CREATE TABLE searches (worker TEXT)")
        first = read(db, "A")
        results = []
        for worker in ("one", "two"):
            external.execute("INSERT INTO searches VALUES (?)", (worker,))
            results.append(compare_and_apply(db, "A", first, "retry", COMPLETED))
        assert results == [True, False]
        assert external.execute("SELECT count(*) FROM searches").fetchone() == (2,)
        assert read(db, "A").state.total().searches - first.state.total().searches == 1


def test_rebasing_after_a_lost_response_can_count_the_same_work_twice(db):
    first = read(db, "A")
    assert compare_and_apply(db, "A", first, "retry", COMPLETED)
    assert not compare_and_apply(db, "A", first, "retry", COMPLETED)
    assert compare_and_apply(db, "A", read(db, "A"), "retry", COMPLETED)
    assert read(db, "A").state.total() == Outcome("COMPLETED", 3)


def test_revision_exhaustion_does_not_reuse_a_version(db):
    with db:
        db.execute("UPDATE heads SET revision = ? WHERE task = 'A'", (2**63 - 1,))
    last = read(db, "A")
    with pytest.raises(sqlite3.IntegrityError):
        compare_and_apply(db, "A", last, "retry", COMPLETED)
    assert read(db, "A") == last


def test_rollback_of_the_authoritative_row_reopens_the_old_head(db):
    old = read(db, "A")
    assert compare_and_apply(db, "A", old, "retry", COMPLETED)
    with db:
        db.execute("UPDATE heads SET revision = 0, payload = ? WHERE task = 'A'",
                   (old.state.dump(),))
    # Violates the non-rollback assumption. The comparison has lost all evidence.
    assert compare_and_apply(db, "A", old, "retry", PARTIAL)
