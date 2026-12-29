"""Compare SQLite outcomes with the first delivered message in every schedule."""
import sqlite3
from contextlib import closing
from itertools import permutations

if __package__:
    from . import retry_coordination as protocol
else:
    import retry_coordination as protocol


def check_revocation():
    """Two in-flight executions, two cancellations, two receipt checks and a write."""
    local = protocol.local
    orders = sorted(set(permutations("DDCCAAW")))
    revoked = blocked = recovered = 0
    for order in orders:
        with closing(sqlite3.connect(":memory:")) as a, closing(sqlite3.connect(":memory:")) as b:
            protocol.initialize(a, b)
            with a:
                a.execute("INSERT INTO heads VALUES ('T','life',0,?)",
                          (local.Checkpoint(None, local.FAILED).dump(),))
            req = protocol.Request("one", local.read(a, "T"), 2)
            protocol.reserve(a, req)
            execute, = protocol.pending(a)
            protocol.request_cancel(a, req)
            cancel, = protocol.cancellations(a)

            first = min(order.index("D"), order.index("C"))
            executed = order[first] == "D"
            revoked += not executed
            ack = next((i for i, event in enumerate(order) if event == "A" and i > first),
                       len(order))
            wrote = order.index("W") > ack
            blocked += not wrote
            # Append a recovery check if both scheduled reads preceded the decision.
            recovered += ack == len(order)
            for i, event in enumerate(order + ("A",)):
                if event == "D":
                    expected = "applied" if i == first else ("replay" if executed else "revoked")
                    actual = protocol.receive(b, execute)
                elif event == "C":
                    expected = "too late" if executed else "revoked"
                    actual = protocol.cancel(b, cancel)
                elif event == "A":
                    expected = (i == ack and executed, i == ack and not executed)
                    actual = (protocol.finish(a, b, req), protocol.confirm_revocation(a, b, req))
                else:
                    expected = wrote
                    actual = local.compare_and_apply(a, "T", local.read(a, "T"),
                                                     "record", local.PARTIAL)
                units, = b.execute("SELECT units FROM meter").fetchone()
                if actual != expected or units != (2 if executed and i >= first else 0):
                    raise AssertionError((order, i, actual, expected, units))
                if i < ack and local.read(a, "T") != req.expected:
                    raise AssertionError(("early release", order, i))
            last = local.Outcome("COMPLETED", 3) if executed else local.FAILED
            state = local.Checkpoint(last, local.PARTIAL) if wrote else local.Checkpoint(None, last)
            if local.read(a, "T") != local.Snapshot("T", "life", 1 + wrote, state):
                raise AssertionError(("wrong settlement", order))
    print(f"{len(orders)} schedules | {revoked} revoked | {len(orders)-revoked} executed | "
          f"{blocked} writes blocked | {recovered} needed recovery")
    return len(orders), revoked, blocked, recovered
