"""Two independent SQLite stores, one trusted dispatcher and one additive effect."""
import json
import sqlite3
from contextlib import closing, contextmanager
from dataclasses import dataclass
from itertools import permutations

if __package__:
    from . import retry_atomic as local
else:
    import retry_atomic as local


@dataclass(frozen=True)
class Request:
    key: str
    expected: local.Snapshot
    units: int

    def __post_init__(self):
        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("Expected a stable operation ID")
        if type(self.units) is not int or self.units <= 0:
            raise ValueError("Expected a positive integer cost")

    def body(self):
        s = self.expected
        return json.dumps([s.task, s.generation, s.revision, s.state.dump(), self.units])


@contextmanager
def _write(db):
    """Own one store's transaction, including on autocommit connections."""
    if db.in_transaction:
        raise ValueError("Expected an idle connection")
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.execute("COMMIT")
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")


def initialize(authority, receiver):
    local.initialize(authority)
    authority.executescript("""
        CREATE TABLE intents (
            id TEXT PRIMARY KEY NOT NULL, task TEXT NOT NULL, body TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK(status IN ('pending', 'cancelling', 'done', 'revoked'))
        );
        CREATE UNIQUE INDEX pending_task ON intents(task) WHERE status IN ('pending', 'cancelling');
        CREATE TRIGGER hold_insert BEFORE INSERT ON heads
        WHEN EXISTS (SELECT 1 FROM intents WHERE task = NEW.task AND status IN ('pending', 'cancelling'))
        BEGIN SELECT RAISE(IGNORE); END;
        CREATE TRIGGER hold_update BEFORE UPDATE ON heads
        WHEN EXISTS (SELECT 1 FROM intents WHERE task IN (OLD.task, NEW.task) AND status IN ('pending', 'cancelling'))
        BEGIN SELECT RAISE(IGNORE); END;
        CREATE TRIGGER hold_delete BEFORE DELETE ON heads
        WHEN EXISTS (SELECT 1 FROM intents WHERE task = OLD.task AND status IN ('pending', 'cancelling'))
        BEGIN SELECT RAISE(IGNORE); END;
    """)
    receiver.executescript("""
        CREATE TABLE meter (units INTEGER NOT NULL CHECK(typeof(units) = 'integer'));
        INSERT INTO meter VALUES (0);
        CREATE TABLE receipts (
            id TEXT PRIMARY KEY NOT NULL, body TEXT NOT NULL,
            decision TEXT NOT NULL CHECK(decision IN ('applied', 'revoked'))
        );
    """)


def _intent(authority, key):
    return authority.execute("SELECT task, body, status FROM intents WHERE id = ?",
                             (key,)).fetchone()


def _meter_value(receiver):
    rows = receiver.execute("SELECT units FROM meter LIMIT 2").fetchall()
    if len(rows) != 1:
        raise sqlite3.IntegrityError("Expected exactly one receiver meter")
    return rows[0][0]


def reserve(authority, request):
    """Persist the outbox entry and exclude competing writes at the same instant."""
    s = request.expected
    with _write(authority):
        prior = _intent(authority, request.key)
        if prior:
            if prior[:2] != (s.task, request.body()):
                return "conflict"
            return prior[2]
        if s.revision >= 2**63 - 1 or local.read(authority, s.task) != s:
            return "conflict"
        if authority.execute("SELECT 1 FROM intents WHERE task = ? AND status IN ('pending', 'cancelling')",
                             (s.task,)).fetchone():
            return "busy"
        authority.execute("INSERT INTO intents(id, task, body) VALUES (?, ?, ?)",
                          (request.key, s.task, request.body())).fetchall()
        if (_intent(authority, request.key) != (s.task, request.body(), "pending")
                or local.read(authority, s.task) != s):
            raise sqlite3.IntegrityError("Reservation did not preserve the expected intent and head")
    return "pending"


def request_cancel(authority, request):
    """Stop new dispatches. A previously dispatched copy may still win."""
    s = request.expected
    with _write(authority):
        prior = _intent(authority, request.key)
        if not prior or prior[:2] != (s.task, request.body()):
            return "conflict"
        if prior[2] != "pending":
            return prior[2]
        authority.execute("UPDATE intents SET status = 'cancelling' WHERE id = ?",
                          (request.key,)).fetchall()
        if (_intent(authority, request.key) != (s.task, request.body(), "cancelling")
                or local.read(authority, s.task) != s):
            raise sqlite3.IntegrityError("Failed to retain the hold during cancellation")
    return "cancelling"


def pending(authority):
    """Execution messages still eligible for dispatch."""
    return _messages(authority, "pending")


def cancellations(authority):
    """Cancellation messages to send or resend, including after restart."""
    return _messages(authority, "cancelling")


def _messages(authority, status):
    if authority.in_transaction:
        raise ValueError("Cannot publish from an open transaction")
    rows = authority.execute("SELECT id, body FROM intents WHERE status = ? ORDER BY id",
                             (status,))
    requests = []
    for key, body in rows:
        task, generation, revision, payload, units = json.loads(body)
        state = local.Checkpoint.restore(payload)
        requests.append(Request(key, local.Snapshot(task, generation, revision, state), units))
    return requests


def _receipt(receiver, key):
    return receiver.execute("SELECT body, decision FROM receipts WHERE id = ?", (key,)).fetchone()


def receive(receiver, request):
    """Deliver a trusted execution message, possibly after cancellation."""
    return _decide(receiver, request, "applied")


def cancel(receiver, request):
    """Deliver a trusted cancellation message. The first committed decision wins."""
    return _decide(receiver, request, "revoked")


def _decide(receiver, request, decision):
    with _write(receiver):
        prior = _receipt(receiver, request.key)
        if prior:
            if prior[0] != request.body():
                return "conflict"
            if prior[1] == "revoked":
                return "revoked"
            return "replay" if decision == "applied" else "too late"
        before = _meter_value(receiver)
        delta = request.units if decision == "applied" else 0
        if delta:
            receiver.execute("UPDATE meter SET units = units + ?", (delta,)).fetchall()
        receiver.execute("INSERT INTO receipts VALUES (?, ?, ?)",
                         (request.key, request.body(), decision)).fetchall()
        # Check both final values after any triggers, inside the same transaction.
        if (_meter_value(receiver) != before + delta
                or _receipt(receiver, request.key) != (request.body(), decision)):
            raise sqlite3.IntegrityError("Meter and receipt disagree with the decision")
    return decision


def finish(authority, receiver, request):
    """Settle execution even if a cancellation request crossed its receipt."""
    return _settle(authority, receiver, request, "applied")


def confirm_revocation(authority, receiver, request):
    """Release only on a matching committed revocation, with no usage change."""
    return _settle(authority, receiver, request, "revoked")


def _settle(authority, receiver, request, decision):
    if receiver.in_transaction:
        raise ValueError("Cannot acknowledge an uncommitted receipt")
    if _receipt(receiver, request.key) != (request.body(), decision):
        return False
    s = request.expected
    status = "done" if decision == "applied" else "revoked"
    with _write(authority):
        prior = _intent(authority, request.key)
        if not prior or prior[:2] != (s.task, request.body()):
            return False
        if prior[2] != "cancelling" and not (prior[2] == "pending" and decision == "applied"):
            return False
        mark = authority.execute("UPDATE intents SET status = ? WHERE id = ?", (status, request.key))
        mark.fetchall()
        if mark.rowcount != 1:
            raise sqlite3.IntegrityError("Failed to close the intent")
        if local.read(authority, s.task) != s:
            raise ValueError("Reserved head changed")
        # Revocation also consumes the version. Old snapshots cannot be reused.
        result = s.state
        if decision == "applied":
            result = result.advance("retry", local.Outcome("COMPLETED", request.units))
        change = authority.execute(
            "UPDATE heads SET revision = revision + 1, payload = ? WHERE task = ?",
            (result.dump(), s.task))
        change.fetchall()
        expected = local.Snapshot(s.task, s.generation, s.revision + 1, result)
        if (change.rowcount != 1 or local.read(authority, s.task) != expected
                or _intent(authority, request.key) != (s.task, request.body(), status)):
            raise sqlite3.IntegrityError("Settlement did not advance both intent and head")
    return True


def check_coordination():
    """Two copies, two receipt checks and one competing record, then recovery."""
    blocked = recovered = 0
    schedules = sorted(set(permutations("DDAAW")))
    for order in schedules:
        with closing(sqlite3.connect(":memory:")) as a, closing(sqlite3.connect(":memory:")) as b:
            initialize(a, b)
            with a:
                a.execute("INSERT INTO heads VALUES ('T','life',0,?)",
                          (local.Checkpoint(None, local.FAILED).dump(),))
            req = Request("one", local.read(a, "T"), 2)
            if reserve(a, req) != "pending":
                raise AssertionError(order)
            msg, = pending(a)
            delivered = settled = recorded = False
            for event in order:
                if event == "D":
                    if not delivered and local.read(a, "T") != req.expected:
                        raise AssertionError("First effect would run on a stale authorization")
                    if receive(b, msg) != ("replay" if delivered else "applied"):
                        raise AssertionError(order)
                    delivered = True
                elif event == "A":
                    if finish(a, b, msg) != (delivered and not settled):
                        raise AssertionError(order)
                    settled = delivered
                else:
                    recorded = local.compare_and_apply(a, "T", local.read(a, "T"),
                                                       "record", local.PARTIAL)
                    if recorded != settled:
                        raise AssertionError(order)
                    blocked += not recorded
            if not settled:
                recovered += 1
                retry, = pending(a)
                if receive(b, retry) != "replay" or not finish(a, b, retry):
                    raise AssertionError(order)
            head = local.read(a, "T")
            units, = b.execute("SELECT units FROM meter").fetchone()
            if units != 2 or head.revision != 1 + recorded or head.state.total().searches != 3 + recorded:
                raise AssertionError((order, head, units))
    print(f"{len(schedules)} schedules | {blocked} competing writes blocked | "
          f"{recovered} needed recovery | one effect and one settlement each")
    return len(schedules), blocked, recovered
