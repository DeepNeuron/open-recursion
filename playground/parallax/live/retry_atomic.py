"""SQLite fixture for the point of use of a local skill outcome."""
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from itertools import permutations
from typing import Optional

if __package__:
    from .retry_restart import Checkpoint
    from .retry_scope import COMPLETED, FAILED, PARTIAL, Outcome
else:
    from retry_restart import Checkpoint
    from retry_scope import COMPLETED, FAILED, PARTIAL, Outcome


@dataclass(frozen=True)
class Snapshot:
    task: str
    generation: str
    revision: int
    state: Checkpoint

    def __post_init__(self):
        if any(not isinstance(s, str) or not s.strip() for s in (self.task, self.generation)):
            raise ValueError("Expected a task and its lifetime identifier")
        if type(self.revision) is not int or self.revision < 0:
            raise ValueError("Expected a nonnegative revision")


def initialize(db):
    db.execute("""CREATE TABLE heads (
        task TEXT PRIMARY KEY NOT NULL,
        generation TEXT NOT NULL,
        revision INTEGER NOT NULL CHECK(typeof(revision) = 'integer' AND revision >= 0),
        payload TEXT NOT NULL
    )""")


def read(db, task):
    row = db.execute("SELECT generation, revision, payload FROM heads WHERE task = ?",
                     (task,)).fetchone()
    if row is None:
        return None
    generation, revision, payload = row
    return Snapshot(task, generation, revision, Checkpoint.restore(payload))


def compare_and_apply(db, task, expected: Optional[Snapshot], operation: str,
                      outcome: Outcome) -> bool:
    """True on commit, False on conflict. Storage errors propagate to the caller."""
    if db.in_transaction:
        raise ValueError("This fixture must own the transaction")
    if expected is None or expected.task != task:
        return False
    # Compute only a pure local transition before acquiring the write lock.
    updated = expected.state.advance(operation, outcome)
    with db:
        change = db.execute("""
            UPDATE heads SET revision = revision + 1, payload = ?
            WHERE task = ? AND generation = ? AND revision = ? AND payload = ?
        """, (updated.dump(), task, expected.generation, expected.revision, expected.state.dump()))
        # With PRAGMA count_changes the UPDATE yields a row. Finish the
        # statement before committing or consulting the affected row count.
        change.fetchall()
    return change.rowcount == 1


def check_atomic():
    """All orderings of three read/use pairs against a list of committed applications."""
    actions = {"A": ("retry", COMPLETED), "B": ("retry", PARTIAL), "C": ("record", FAILED)}
    runs = applied = conflicts = contested = 0
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
        initialize(db)
        for order in permutations("aAbBcC"):
            if any(order.index(key) < order.index(key.lower()) for key in actions):
                continue
            runs += 1
            task = str(runs)
            db.execute("INSERT INTO heads VALUES (?, 'first', 0, ?)",
                       (task, Checkpoint(None, FAILED).dump()))
            applications = [FAILED]
            commits = 0
            reads = {}
            lost_race = False
            for event in order:
                if event.islower():
                    reads[event.upper()] = (commits, read(db, task))
                    continue
                seen, candidate = reads[event]
                op, outcome = actions[event]
                accepted = compare_and_apply(db, task, candidate, op, outcome)
                if accepted != (seen == commits):
                    raise AssertionError((order, event, seen, commits))
                if accepted:
                    commits += 1
                    applied += 1
                    if op == "record":
                        applications.append(outcome)
                    else:
                        cost = applications[-1].searches + outcome.searches
                        applications[-1] = Outcome(outcome.status, cost)
                else:
                    conflicts += 1
                    lost_race = True
                # At most two applications here. Compare both slots after every use.
                earlier = applications[0] if len(applications) == 2 else None
                expected = Checkpoint(earlier, applications[-1])
                if read(db, task) != Snapshot(task, "first", commits, expected):
                    raise AssertionError((order, event, applications))
            contested += lost_race
    print(f"{runs} schedules | {applied} commits | {conflicts} conflicts in "
          f"{contested} schedules | all local transitions matched")
    return runs, applied, conflicts, contested
