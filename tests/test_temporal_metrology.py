"""Synthetic known-answer tests, not empirical model measurements."""
from collections import Counter
from dataclasses import FrozenInstanceError
from fractions import Fraction
from itertools import product
from math import log2

import pytest

from calibration.epistemic_circularity.circularity import Edge, Graph, Kind, Node, Relation
from calibration.temporal_metrology.temporal import _lagged_pairs, measure_motif, measure_retention


def test_balanced_independent_pairs():
    r = measure_retention(tuple("00110"), 1)
    assert r.complete_pairs == 4
    assert r.joint_counts == (("0", "0", 1), ("0", "1", 1), ("1", "0", 1), ("1", "1", 1))
    assert r.source_entropy_bits == r.target_entropy_bits == 1.0
    assert r.mutual_information_bits == r.boundary_retention == 0.0


@pytest.mark.parametrize("lag", [1, 2, 3])
def test_periodicity_looks_like_perfect_retention(lag):
    r = measure_retention(tuple("010101010"), lag)
    assert r.boundary_retention == pytest.approx(1.0)
    assert r.status == "estimated"
    assert r.uncertainty == "not-estimated"


def test_nonuniform_perfect_dependence():
    r = measure_retention(tuple("00010001"), 4)
    expected = -(3 / 4 * log2(3 / 4) + 1 / 4 * log2(1 / 4))
    assert r.source_entropy_bits == pytest.approx(expected)
    assert r.mutual_information_bits == pytest.approx(expected)
    assert r.boundary_retention == pytest.approx(1.0)


def test_retention_orders_the_full_joint_table_at_most_once(monkeypatch):
    from calibration.temporal_metrology import temporal

    # The two marginal entropy sorts are much smaller than the joint table.
    sizes = []

    def track_sort(values, **kwargs):
        rows = sorted(values, **kwargs)
        sizes.append(len(rows))
        return rows

    monkeypatch.setattr(temporal, "sorted", track_sort, raising=False)
    labels = "ponmlkjihgfedcba"
    pairs = list(product(labels, repeat=2)) * 2
    sources, targets = zip(*pairs)
    r = measure_retention(sources + targets, len(pairs))

    assert r.joint_counts == tuple((a, b, 2) for a, b in product(sorted(labels), repeat=2))
    assert r.complete_pairs == len(pairs)
    assert r.boundary_retention == 0.0
    assert sizes.count(len(r.joint_counts)) <= 1


def test_asymmetry_uses_source_not_target_entropy():
    r = measure_retention(("a", "b", "c", "x", "x", "y"), 3)
    assert r.source_entropy_bits == pytest.approx(log2(3))
    assert r.mutual_information_bits == pytest.approx(r.target_entropy_bits)
    assert r.boundary_retention == pytest.approx(r.target_entropy_bits / log2(3))


@pytest.mark.parametrize("states,lag", [((), 1), (("a",), 2), ((None, "a", None), 1)])
def test_no_complete_pairs(states, lag):
    r = measure_retention(states, lag)
    assert r.status == "no-complete-pairs"
    assert r.boundary_retention is None and r.mutual_information_bits is None
    assert r.complete_pairs == 0 and r.missing_pairs == r.possible_pairs


def test_zero_source_entropy_is_undefined_not_one_or_zero():
    r = measure_retention(tuple("aaa"), 1)
    assert r.source_entropy_bits == r.mutual_information_bits == 0.0
    assert r.boundary_retention is None
    assert r.status == "zero-source-entropy"


def test_constant_target_with_variable_source_is_zero():
    r = measure_retention(("a", "b", "c", "x", "x", "x"), 3)
    assert r.source_entropy_bits > 0
    assert r.target_entropy_bits == r.boundary_retention == 0.0


def test_marginal_counts_use_only_complete_pairs_and_keep_multiplicity():
    # At lag six the complete pairs are b→y twice, a→x and a→y.
    r = measure_retention(("b", "a", "b", "unused", None, "a",
                           "y", "x", "y", None, "unused", "y"), 6)
    assert r.complete_pairs == 4
    assert r.source_counts == (("a", 2), ("b", 2))
    assert r.target_counts == (("x", 1), ("y", 3))


def test_missing_slots_not_compressed_and_pair_conditioned_entropy():
    r = measure_retention(("a", None, "b", "a", "b"), 1)
    assert (r.possible_pairs, r.complete_pairs, r.missing_pairs) == (4, 2, 2)
    assert r.joint_counts == (("a", "b", 1), ("b", "a", 1))
    assert r.boundary_retention == pytest.approx(1.0)


def test_lag_crosses_gap_without_imputation():
    r = measure_retention(("a", None, "b"), 2)
    assert r.complete_pairs == 1 and r.joint_counts == (("a", "b", 1),)
    assert r.boundary_retention is None


@pytest.mark.parametrize("lag", [0, -1, True, 1.5, "1", None])
def test_invalid_lags(lag):
    with pytest.raises(ValueError):
        measure_retention((), lag)
    with pytest.raises(ValueError):
        measure_motif((), ("a",), lag)


@pytest.mark.parametrize("states", [["a"], ("",), (" a",), (1,), (True,)])
def test_invalid_states(states):
    with pytest.raises(ValueError):
        measure_retention(states, 1)


def test_all_short_binary_or_missing_sequences_against_entropy_identity():
    def entropy(values):
        if not values:
            return None
        return -sum((values.count(x) / len(values)) * log2(values.count(x) / len(values))
                    for x in set(values))
    for states in product(("a", "b", None), repeat=5):
        for lag in (1, 2, 3, 4, 5):
            pairs = [(a, b) for a, b in zip(states, states[lag:]) if a is not None and b is not None]
            r = measure_retention(states, lag)
            assert r.complete_pairs == len(pairs)
            assert r.source_counts == tuple(sorted(Counter(a for a, _ in pairs).items()))
            assert r.target_counts == tuple(sorted(Counter(b for _, b in pairs).items()))
            if pairs:
                hx = entropy([a for a, _ in pairs])
                hy = entropy([b for _, b in pairs])
                mi = hx + hy - entropy(pairs)
                assert r.mutual_information_bits == pytest.approx(mi, abs=1e-12)
                if hx == 0:
                    assert r.boundary_retention is None
                else:
                    assert 0 <= r.boundary_retention <= 1
                    assert r.boundary_retention == pytest.approx(mi / hx, abs=1e-12)


def graph(ids=("a", "b"), edges=(("a", "b"), ("b", "a")), relation=Relation.DEPENDS_ON):
    return Graph(tuple(Node(n, Kind.CLAIM) for n in ids),
                 tuple(Edge(a, b, relation) for a, b in edges))


def test_first_lagged_pair_does_not_require_the_remaining_slots():
    class Slots:
        def __len__(self):
            return 4

        def __getitem__(self, index):
            assert isinstance(index, int) and index < 3
            return ("a", None, "b")[index]

    assert next(_lagged_pairs(Slots(), 2)) == ("a", "b")


def test_all_short_motif_sequences_against_explicit_pairs():
    declared = {True: graph(), False: graph(edges=()), None: None}
    for states in product(declared, repeat=4):
        snapshots = tuple(declared[state] for state in states)
        for lag in range(1, len(states) + 1):
            r = measure_motif(snapshots, ("a", "b"), lag)
            pairs = list(zip(states, states[lag:]))
            complete = [(a, b) for a, b in pairs if a is not None and b is not None]
            targets = [b for a, b in complete if a]
            assert r.observations == states
            assert r.possible_pairs == len(pairs)
            assert r.complete_pairs == len(complete)
            assert r.missing_pairs == len(pairs) - len(complete)
            assert r.active_start_pairs == len(targets)
            assert r.active_start_missing_target == pairs.count((True, None))
            assert r.persistent_pairs == sum(targets)
            assert r.endpoint_persistence == (Fraction(sum(targets), len(targets)) if targets else None)


def test_lag_beyond_platform_index_range_has_no_pairs():
    lag = 10**100
    retention = measure_retention(("a", "b"), lag)
    motif = measure_motif((graph(), graph()), ("a", "b"), lag)
    assert retention.possible_pairs == motif.possible_pairs == 0
    assert retention.joint_counts == () and retention.boundary_retention is None
    assert motif.occupancy == 1 and motif.endpoint_persistence is None


def test_motif_counts_and_missing_endpoint():
    active, inactive = graph(), graph(edges=(("a", "b"),))
    snapshots = (active, active, None, inactive, active, graph(ids=("a",), edges=()), active)
    r = measure_motif(snapshots, ("a", "b"), 1)
    assert r.observations == (True, True, None, False, True, None, True)
    assert (r.present_slots, r.not_declared_slots, r.unresolved_slots) == (4, 1, 2)
    assert r.occupancy == Fraction(4, 5)
    assert (r.possible_pairs, r.complete_pairs, r.missing_pairs) == (6, 2, 4)
    assert (r.active_start_pairs, r.persistent_pairs, r.active_start_missing_target) == (1, 1, 2)
    assert r.endpoint_persistence == 1


def test_endpoint_persistence_not_continuous_survival():
    active, inactive = graph(), graph(edges=())
    r = measure_motif((active, inactive, active), ("a", "b"), 2)
    assert r.endpoint_persistence == 1
    assert r.occupancy == Fraction(2, 3)
    assert measure_motif((active, inactive, active), ("a", "b"), 1).endpoint_persistence == 0


def test_motif_no_eligible_denominator():
    r = measure_motif((None, None), ("a", "b"), 1)
    assert r.occupancy is None and r.endpoint_persistence is None
    r = measure_motif((graph(edges=()), graph()), ("a", "b"), 1)
    assert r.occupancy == Fraction(1, 2) and r.endpoint_persistence is None


def test_motif_rotation_and_direction():
    g = graph(ids=("a", "b", "c"), edges=(("a", "b"), ("b", "c"), ("c", "a")))
    assert measure_motif((g,), ("a", "b", "c"), 1) == measure_motif((g,), ("b", "c", "a"), 1)
    assert measure_motif((g,), ("a", "c", "b"), 1).observations == (False,)


def test_self_loop_and_contradiction_not_dependency():
    g = graph(ids=("a",), edges=(("a", "a"),))
    c = graph(ids=("a",), edges=(("a", "a"),), relation=Relation.CONTRADICTS)
    assert measure_motif((g, c), ("a",), 1).observations == (True, False)


@pytest.mark.parametrize("cycle", [(), ("a", "a"), ("",), ["a"], (False,)])
def test_invalid_motif(cycle):
    with pytest.raises(ValueError):
        measure_motif((), cycle, 1)


def test_invalid_snapshots_and_frozen_reports():
    with pytest.raises(ValueError):
        measure_motif([graph()], ("a", "b"), 1)
    with pytest.raises(ValueError):
        measure_motif(("not a graph",), ("a", "b"), 1)
    with pytest.raises(FrozenInstanceError):
        measure_retention(tuple("aba"), 1).status = "changed"
    with pytest.raises(FrozenInstanceError):
        measure_motif((graph(),), ("a", "b"), 1).lag = 2
