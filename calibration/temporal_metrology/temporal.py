"""Descriptive measurements of frozen, discrete temporal observations only."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import fsum, log2

from calibration.epistemic_circularity.circularity import Edge, Graph, Relation


def _validate_lag(lag):
    if type(lag) is not int or lag < 1:
        raise ValueError("lag must be a positive integer number of slots")


def _label(value):
    return type(value) is str and bool(value) and value.strip() == value


@dataclass(frozen=True)
class Retention:
    lag: int
    slots: int
    possible_pairs: int
    complete_pairs: int
    missing_pairs: int
    source_categories: int
    target_categories: int
    joint_counts: tuple[tuple[str, str, int], ...]
    source_entropy_bits: float | None
    target_entropy_bits: float | None
    mutual_information_bits: float | None
    boundary_retention: float | None
    status: str
    uncertainty: str = "not-estimated"

    @property
    def source_counts(self) -> tuple[tuple[str, int], ...]:
        """Counts by starting label among complete pairs, sorted by label."""
        return _label_counts((a, count) for a, _, count in self.joint_counts)

    @property
    def target_counts(self) -> tuple[tuple[str, int], ...]:
        """Counts by ending label among complete pairs, sorted by label."""
        return _label_counts((b, count) for _, b, count in self.joint_counts)


def _label_counts(entries):
    counts = Counter()
    for label, count in entries:
        counts[label] += count
    return tuple(sorted(counts.items()))


def _entropy(counts, n):
    return -fsum((c / n) * log2(c / n) for c in sorted(counts))


def validate_retention_input(states: tuple[str | None, ...], lag: int) -> None:
    """Check a declared trajectory without computing retention."""
    _validate_lag(lag)
    if type(states) is not tuple or any(
        value is not None and not _label(value) for value in states
    ):
        raise ValueError("states must be a tuple of trimmed labels or None")


def measure_retention(states: tuple[str | None, ...], lag: int) -> Retention:
    """Plug-in I(X_t; X_(t+lag))/H(X_t) on the same complete pairs.

    None marks an unobserved slot, not a category. Time is never compressed.
    No inference about population entropy, causality, or internal states.
    """
    validate_retention_input(states, lag)
    possible = max(len(states) - lag, 0)
    pairs = Counter(
        (a, b) for a, b in zip(states, states[lag:])
        if a is not None and b is not None
    )
    n = sum(pairs.values())
    a_counts, b_counts = Counter(), Counter()
    for (a, b), count in pairs.items():
        a_counts[a] += count
        b_counts[b] += count
    hx = hy = mi = score = None
    if not n:
        status = "no-complete-pairs"
    else:
        hx = _entropy(a_counts.values(), n)
        hy = _entropy(b_counts.values(), n)
        mi = fsum(
            (c / n) * log2((c * n) / (a_counts[a] * b_counts[b]))
            for (a, b), c in sorted(pairs.items())
        )
        # Exact bounds hold analytically; clamp only floating-point roundoff.
        upper = min(hx, hy)
        if mi < -1e-12 or mi > upper + 1e-12:
            raise ArithmeticError("mutual information outside entropy bounds")
        mi = max(0.0, min(mi, upper))
        if len(a_counts) == 1:
            status = "zero-source-entropy"
        else:
            status = "estimated"
            score = mi / hx
    return Retention(
        lag, len(states), possible, n, possible - n, len(a_counts), len(b_counts),
        tuple((a, b, c) for (a, b), c in sorted(pairs.items())),
        hx, hy, mi, score, status,
    )


@dataclass(frozen=True)
class MotifPersistence:
    cycle: tuple[str, ...]
    lag: int
    observations: tuple[bool | None, ...]
    present_slots: int
    not_declared_slots: int
    unresolved_slots: int
    occupancy: Fraction | None
    possible_pairs: int
    complete_pairs: int
    missing_pairs: int
    active_start_pairs: int
    persistent_pairs: int
    active_start_missing_target: int
    endpoint_persistence: Fraction | None
    uncertainty: str = "not-estimated"


def validate_motif_input(
    snapshots: tuple[Graph | None, ...], cycle: tuple[str, ...], lag: int,
) -> None:
    """Check a declared cycle and snapshots without measuring persistence."""
    _validate_lag(lag)
    if type(snapshots) is not tuple or any(
        g is not None and type(g) is not Graph for g in snapshots
    ):
        raise ValueError("snapshots must be a tuple of Graph or None")
    if (type(cycle) is not tuple or not cycle
            or any(not _label(v) for v in cycle)
            or len(set(cycle)) != len(cycle)):
        raise ValueError("cycle must be a nonempty tuple of distinct trimmed IDs")


def measure_motif(
    snapshots: tuple[Graph | None, ...], cycle: tuple[str, ...], lag: int,
) -> MotifPersistence:
    """Observe a predeclared simple directed dependency cycle across snapshots.

    True: every specified edge is declared in a slot with all endpoints.
    False: all endpoints exist but at least one edge is not declared.
    None: snapshot or motif endpoint is missing. Other edges are ignored.
    """
    validate_motif_input(snapshots, cycle, lag)
    # Canonical rotation; reversed directed cycles remain distinct.
    start = cycle.index(min(cycle))
    cycle = cycle[start:] + cycle[:start]
    members = set(cycle)
    edges = {
        Edge(a, b, Relation.DEPENDS_ON)
        for a, b in zip(cycle, cycle[1:] + cycle[:1])
    }
    declared = []
    for graph in snapshots:
        if graph is None or not members <= {node.identifier for node in graph.nodes}:
            declared.append(None)
        else:
            declared.append(edges <= set(graph.edges))
    observations = tuple(declared)
    present = sum(v is True for v in observations)
    absent = sum(v is False for v in observations)
    possible = max(len(observations) - lag, 0)
    paired = tuple(zip(observations, observations[lag:]))
    complete = sum(a is not None and b is not None for a, b in paired)
    active_start = sum(a is True and b is not None for a, b in paired)
    persistent = sum(a is True and b is True for a, b in paired)
    missing_target = sum(a is True and b is None for a, b in paired)
    return MotifPersistence(
        cycle, lag, observations, present, absent, len(observations) - present - absent,
        Fraction(present, present + absent) if present + absent else None,
        possible, complete, possible - complete, active_start, persistent, missing_target,
        Fraction(persistent, active_start) if active_start else None,
    )
