"""Local A2A #2670 controls for a split checkpoint recovered from two reads."""
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import Optional

if __package__:
    from .retry_restart import Checkpoint
    from .retry_scope import COMPLETED, FAILED, PARTIAL, Outcome
else:
    from retry_restart import Checkpoint
    from retry_scope import COMPLETED, FAILED, PARTIAL, Outcome


@dataclass(frozen=True)
class Part:
    task: str
    revision: int
    value: Optional[Outcome]


@dataclass(frozen=True)
class Split:
    earlier: Part
    latest: Part

    @classmethod
    def capture(cls, task, revision, state):
        return cls(Part(task, revision, state.earlier), Part(task, revision, state.latest))

    def unchecked(self):
        """Replay what the old local fixture would do after discarding the labels."""
        return Checkpoint.restore(Checkpoint(self.earlier.value, self.latest.value).dump())


@dataclass(frozen=True)
class Head:
    """Trusted current reference supplied separately from the two reads."""
    task: str
    revision: int
    digest: bytes

    def __post_init__(self):
        if not isinstance(self.task, str) or not self.task.strip():
            raise ValueError("Expected a task identity")
        if type(self.revision) is not int or self.revision < 0:
            raise ValueError("Expected a nonnegative revision")

    @classmethod
    def commit(cls, task, revision, state):
        # Local serialization only. Field names distinguish the two roles.
        return cls(task, revision, sha256(state.dump().encode()).digest())


def restore(task: str, saved: Optional[Split], head: Optional[Head]) -> Optional[Checkpoint]:
    """Return None (scope unknown) unless both parts match the trusted commit."""
    if head is None or head.task != task or saved is None:
        return None
    for part in (saved.earlier, saved.latest):
        if not isinstance(part, Part) or part.task != task:
            return None
        if type(part.revision) is not int or part.revision != head.revision:
            return None
    if not isinstance(saved.latest.value, Outcome):
        return None
    if saved.earlier.value is not None and not isinstance(saved.earlier.value, Outcome):
        return None
    state = saved.unchecked()
    return state if Head.commit(task, head.revision, state).digest == head.digest else None


def check_lineage():
    """Compare each faulty read to a fresh control before and after the same retry."""
    def compare(name, task, revision, current, candidate, expected, observed):
        head = Head.commit(task, revision, current)
        fresh = Split.capture(task, revision, current)
        if restore(task, fresh, head) != current or restore(task, candidate, head) is not None:
            raise AssertionError(name)
        raw = candidate.unchecked()
        if raw.latest != current.latest or raw.total() != current.total():
            raise AssertionError(f"{name} changed the visible starting outcome")
        good = current.advance("retry", COMPLETED).total()
        bad = raw.advance("retry", COMPLETED).total()
        if (good, bad) != (expected, observed) or good.searches != bad.searches:
            raise AssertionError((name, good, bad))
        print(f"{name} | fresh {good.status} | unchecked {bad.status} | "
              f"searches {good.searches} each | candidate scope unknown")

    # @eshaanjain26's swap on the equal-count pair, in both directions.
    a, b = Checkpoint(COMPLETED, FAILED), Checkpoint(PARTIAL, FAILED)
    left, right = Split.capture("A", 2, a), Split.capture("B", 2, b)
    done, open_work = Outcome("COMPLETED", 3), Outcome("PARTIAL", 3)
    compare("A with B prefix", "A", 2, a, Split(right.earlier, left.latest), done, open_work)
    compare("B with A prefix", "B", 2, b, Split(left.earlier, right.latest), open_work, done)

    # A cached first application, read before it became the earlier aggregate.
    first = Checkpoint(None, PARTIAL)
    repaired = first.advance("retry", Outcome("COMPLETED", 0))
    current = repaired.advance("record", FAILED)
    fresh = Split.capture("A", 3, current)
    old = Part("A", 1, first.total())
    compare("stale first application", "A", 3, current, Split(old, fresh.latest), done, open_work)
    # A writer copied stale content into a part bearing today's revision.
    relabeled = replace(old, revision=3)
    compare("current labels, stale value", "A", 3, current, Split(relabeled, fresh.latest),
            done, open_work)

    # #281's whole-pair rollback passes a check comparing only the two revisions.
    failure = Outcome("FAILED", 0)
    prior = Checkpoint(COMPLETED, failure)
    now = prior.advance("record", failure)
    compare("whole old pair", "A", 3, now, Split.capture("A", 2, prior),
            Outcome("PARTIAL", 2), Outcome("COMPLETED", 2))
