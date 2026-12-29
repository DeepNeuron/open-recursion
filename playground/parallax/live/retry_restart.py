"""Restart controls for one skill, sequential delivery and latest-only retry."""
import json
from dataclasses import dataclass
from itertools import product
from typing import Optional

if __package__:
    from .retry_scope import Outcome, _aggregate
else:
    from retry_scope import Outcome, _aggregate


@dataclass(frozen=True)
class Checkpoint:
    earlier: Optional[Outcome]
    latest: Outcome

    def total(self):
        if self.earlier is None:
            return self.latest
        return _aggregate((self.earlier, self.latest))

    def advance(self, operation, outcome):
        if operation == "record":
            return Checkpoint(self.total(), outcome)
        if operation == "retry":
            updated = Outcome(outcome.status, self.latest.searches + outcome.searches)
            return Checkpoint(self.earlier, updated)
        if operation == "replace":
            return Checkpoint(None, outcome)
        raise ValueError(f"Unknown operation: {operation}")

    def dump(self):
        """Private local fixture. Both fields belong to the same committed step."""
        return json.dumps({
            "earlier": None if self.earlier is None else vars(self.earlier),
            "latest": vars(self.latest),
        })

    @classmethod
    def restore(cls, data):
        saved = json.loads(data)
        earlier = saved["earlier"]
        return cls(None if earlier is None else Outcome(**earlier), Outcome(**saved["latest"]))


def histories():
    """One application, then three steps, with a possible restart before each."""
    outcomes = [Outcome(s, 1) for s in ("COMPLETED", "FAILED", "PARTIAL")]
    steps = [("record", o) for o in outcomes]
    steps += [("retry", Outcome(o.status, cost)) for o in outcomes for cost in (0, 1)]
    for first in outcomes:
        for tail in product(steps, repeat=3):
            for cuts in product((False, True), repeat=3):
                yield first, tail, cuts


def check_restarts():
    """Compare every prefix with an uninterrupted list of application statuses."""
    runs = changed = masked = 0
    for first, tail, cuts in histories():
        statuses = [first.status]
        searches = first.searches
        split = combined = Checkpoint(None, first)
        diverged = False
        for (op, outcome), restart in zip(tail, cuts):
            if restart:
                split = Checkpoint.restore(split.dump())
                combined = Checkpoint(None, combined.total())
            split = split.advance(op, outcome)
            combined = combined.advance(op, outcome)

            if op == "record":
                statuses.append(outcome.status)
            else:
                statuses[-1] = outcome.status
            searches += outcome.searches
            status = statuses[0] if all(s == statuses[0] for s in statuses) else "PARTIAL"
            expected = Outcome(status, searches)
            if split.total() != expected or combined.total().searches != searches:
                raise AssertionError((first, tail, cuts, expected, split, combined))
            diverged |= combined.total() != expected
        runs += 1
        changed += diverged
        masked += diverged and combined.total() == expected
    print(f"{runs} schedules | split matched every step | aggregate-only status differed "
          f"in {changed} schedules, including {masked} that matched again at the end")
    return runs, changed, masked
