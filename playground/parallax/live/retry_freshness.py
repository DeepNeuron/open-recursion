"""Local freshness comparisons for one task lifetime at a specified read."""
from dataclasses import dataclass
from itertools import product
from typing import Optional

if __package__:
    from .retry_lineage import Head, Split, restore
    from .retry_restart import Checkpoint
    from .retry_scope import COMPLETED, Outcome
else:
    from retry_lineage import Head, Split, restore
    from retry_restart import Checkpoint
    from retry_scope import COMPLETED, Outcome


@dataclass(frozen=True)
class Comparison:
    """One bit plus its query context. The fixture assumes trusted delivery."""
    candidate: Head
    read_id: str
    matches: bool


def compare_at_read(candidate: Head, read_id: str, current: Head) -> Optional[Comparison]:
    """Simulate the source side. Only this side sees the actual committed head."""
    if candidate.task != current.task:
        return None
    return Comparison(candidate, read_id, candidate == current)


def assess_freshness(task: str, saved: Optional[Split], head: Optional[Head], read_id: str,
                     *, comparison: Optional[Comparison] = None,
                     observed: Optional[Head] = None) -> str:
    """Grade the local pair at this read. An earlier observation gives a floor."""
    if head is None or restore(task, saved, head) is None:
        return "unknown"
    if not isinstance(read_id, str) or not read_id.strip():
        return "unknown"
    newer_seen = False
    if observed is not None:
        if observed.task != task:
            return "unknown"
        if observed.revision == head.revision and observed != head:
            return "unknown"  # Two values at one revision violate the model.
        newer_seen = observed.revision > head.revision
    if comparison is None:
        return "not current" if newer_seen else "unknown"
    if (comparison.candidate != head or comparison.read_id != read_id
            or type(comparison.matches) is not bool):
        return "unknown"
    if comparison.matches and newer_seen:
        return "unknown"  # The two trusted sources disagree.
    return "current" if comparison.matches else "not current"


def separates(labels, window):
    """Can a decoder distinguish current from every allowed rollback?"""
    if type(window) is not int or window < 0:
        raise ValueError("Expected a nonnegative rollback limit")
    return all(labels[old] != labels[now]
               for now in range(len(labels))
               for old in range(max(0, now - window), now))


def check_freshness():
    # Same local bytes in two worlds. In one, a zero-cost record was lost.
    failed = Outcome("FAILED", 0)
    prior = Checkpoint(COMPLETED, failed)
    later = prior.advance("record", failed)
    pair = Split.capture("A", 2, prior)
    old, new = Head.commit("A", 2, prior), Head.commit("A", 3, later)
    if prior.total() != later.total() or restore("A", pair, old) != prior:
        raise AssertionError("Expected indistinguishable local reads")
    before = compare_at_read(old, "before", old)
    after = compare_at_read(old, "after", new)
    for name, read, answer, floor, expected in [
        ("current at first read", "before", before, None, "current"),
        ("both rolled back", "after", None, None, "unknown"),
        ("equal prior observation", "after", None, old, "unknown"),
        ("newer prior observation", "after", None, new, "not current"),
        ("replayed yes", "after", before, None, "unknown"),
        ("live comparison", "after", after, None, "not current"),
        ("conflicting evidence", "before", before, new, "unknown"),
    ]:
        result = assess_freshness("A", pair, old, read, comparison=answer, observed=floor)
        if result != expected:
            raise AssertionError((name, result, expected))
        print(f"{name} | {result}")

    # Negative control: a fresh request to a lagging source still gets a yes.
    lagging = compare_at_read(old, "after", old)
    if assess_freshness("A", pair, old, "after", comparison=lagging) != "current":
        raise AssertionError("Expected the lagging source to fool the local check")
    print("lagging source | false current despite a new read ID")

    # Exhaust every map from five commits to k labels for k = 1 through 5.
    # The candidate revision is known. A reusable label depends only on now.
    minima = []
    for window in range(5):
        counts = {}
        for k in range(1, 6):
            maps = product(range(k), repeat=5)
            counts[k] = sum(separates(labels, window) for labels in maps)
        minima.append(min(k for k, count in counts.items() if count))
    if minima != [1, 2, 3, 4, 5]:
        raise AssertionError(minima)
    print(f"five commits | rollback limits 0..4 | minimum reusable labels {minima}")
