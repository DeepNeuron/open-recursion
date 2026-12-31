"""Independent generative and arithmetic checks of experimental self-grounding."""

from itertools import combinations, product
from math import inf
from statistics import pvariance

import pytest

from calibration.experimental_self_grounding.experiment import (
    Probe,
    Rig,
    responses,
    scatter,
)


def bench(h, a, s, fault=None, radius=0):
    return tuple(
        Probe(i, j, h + x + y + (17 if (i, j) == fault else 0), radius)
        for i, x in enumerate(a)
        for j, y in enumerate(s)
    )


def test_no_absolute_reference():
    a, s = (0, 3, 0), (-4, 0, 0)
    data = bench(2, a, s)
    for offset in (-(10**6), 10**6):
        assert data == bench(2 - offset, [x + offset for x in a], s)
        assert data == bench(2 - offset, a, [x + offset for x in s])
    out = Rig(3, 3, data, 1).infer()
    assert out["medium"] == out["S0"] == out["A1"] == ((-inf, inf),)
    assert out["S1/S0"] == ((4, 4),)
    assert out["A1/A0"] == ((3, 3),)


def test_all_single_probe_failures():
    # No shortest paths in this oracle. Generate the true instruments,
    # then enumerate each possible placement of one fabricated measurement.
    devices = [v for v in product((-1, 0, 1), repeat=3) if v.count(0) >= 2]
    for a, s, fault in product(devices, devices, [None, *product(range(3), repeat=2)]):
        h = 3
        out = Rig(3, 3, bench(h, a, s, fault), 1, 1, 1).infer()
        assert out["medium"] == ((h, h),)
        for bank, row in (("A", a), ("S", s)):
            for i, x in enumerate(row):
                assert out[f"{bank}{i}"] == ((x, x),)


def test_each_omission_has_a_witness():
    # With one missing pairing, its actuator has two remaining tests.
    # Changing that actuator and splitting the two reports costs each
    # explanation one bad measurement.
    for i, j in product(range(3), repeat=2):
        cells = [(a, s) for a, s in product(range(3), repeat=2) if (a, s) != (i, j)]
        edge = next(e for e in cells if e[0] == i)
        data = tuple(Probe(a, s, 4 if (a, s) == edge else 0) for a, s in cells)
        rig = Rig(3, 3, data, 1, 1, 1)
        assert rig.infer()[f"A{i}"] == ((0, 0), (4, 4))
        assert rig.widths()[f"A{i}"] == inf


def test_sharp_diameter():
    # Two worlds attain width six on the medium. The only common nominal
    # row/column intersection is bypassed by one false probe.
    data = tuple(Probe(i, j, 0, 1) for i, j in product(range(3), repeat=2))
    design = Rig(3, 3, data, 1, 1, 1)
    assert design.widths()["medium"] == 6
    assert design.widths()["S0"] == 4
    assert Rig(3, 3, data, 2, 1, 1).widths()["medium"] == inf
    # Find a witness independently by intersecting per-cell error bars.
    for a, b in product(range(-6, 7), repeat=2):
        first = bench(3, (0, a, 0), (0, 0, b))
        second = bench(-3, (0, 0, -a), (0, -b, 0))
        conflicts = [
            i
            for i, (x, y) in enumerate(zip(first, second, strict=True))
            if abs(x.reading - y.reading) > 2
        ]
        if len(conflicts) <= 2:
            break
    assert len(conflicts) <= 2
    record = tuple(
        Probe(
            x.actuator,
            x.sensor,
            (x.reading if i == conflicts[0] else y.reading)
            if i in conflicts
            else (x.reading + y.reading) // 2,
            1,
        )
        for i, (x, y) in enumerate(zip(first, second, strict=True))
    )
    bounds = Rig(3, 3, record, 1, 1, 1).infer()["medium"]
    assert (bounds[0][0], bounds[-1][1]) == (-3, 3)


def test_brute_force_mixed_radii():
    # Small exact projections by direct substitution, without a graph solver.
    # A0 is nominal. At least one of three sensors is nominal. Each |y| <= 1,
    # so |h| <= 2 and |s| <= 4 for every feasible assignment.
    for values in product(range(-1, 2), repeat=3):
        edges = tuple(Probe(0, j, x, j % 2) for j, x in enumerate(values))
        inferred = Rig(1, 3, edges, 0, 0, 2).infer()
        worlds = [
            (h, *s)
            for h in range(-2, 3)
            for s in product(range(-4, 5), repeat=3)
            if 0 in s
            and all(abs(h + s[p.sensor] - p.reading) <= p.radius for p in edges)
        ]
        for col, label in enumerate(["medium", "S0", "S1", "S2"]):
            assert {k for lo, hi in inferred[label] for k in range(lo, hi + 1)} == {
                w[col] for w in worlds
            }


def test_inconsistent_contract():
    bad = (Probe(0, 0, 2), Probe(0, 0, 3))
    assert all(v == () for v in Rig(1, 1, bad).infer().values())
    with pytest.raises(ValueError):
        Rig(1, 1, (Probe(1, 0, 0),))
    with pytest.raises(ValueError):
        Rig(1, 1, (Probe(0, 0, True),))


def test_common_vs_private():
    # All sign combinations yield exact sample orthogonality.
    samples = list(product((-1, 1), repeat=4))
    b = [3 * x + nb for x, _, nb, _ in samples]
    c = [2 * x + nc for x, _, _, nc in samples]
    shared = [16 * x for x, *_ in samples]
    private = [16 * na for _, na, _, _ in samples]
    assert sorted(shared) == sorted(private)
    assert pvariance(shared) == pvariance(private) == 256
    assert scatter(shared, b, c) == (256, 0)
    assert scatter(private, b, c) == (0, 256)
    assert scatter([16 * x + 2 * na for x, na, _, _ in samples], b, c) == (256, 4)
    assert scatter([0] * 16, b, c) == (0, 0)


def test_shared_interference():
    # Same traces if the input is constant and every sensor shares pickup.
    pickup = [-3, 3] * 4
    assert scatter(pickup, pickup, pickup) == (9, 0)
    with pytest.raises(ValueError):
        scatter(pickup, [1] * 8, [2] * 8)
    with pytest.raises(ValueError):
        scatter([1, -1, 0], [1, 0, -1], [0, 1, -1])


def test_binary_threshold():
    masks = [x for x in product((False, True), repeat=4) if sum(x) >= 3]
    for a, s, flip in product(masks, masks, range(-1, 16)):
        matrix = [
            [(x and y) ^ (4 * i + j == flip) for j, y in enumerate(s)]
            for i, x in enumerate(a)
        ]
        assert responses(matrix, 1) == (a, s)
    # Two responsive peers and one lie leave a tie.
    for f in range(1, 6):
        for locations in combinations(range(2 * f), f):
            record = [i in locations for i in range(2 * f)]
            assert record.count(True) == record.count(False) == f
    with pytest.raises(ValueError):
        responses([[False] * 4] * 4, 1)
    with pytest.raises(TypeError):
        responses([[None]], 0)


def test_two_sensors_same_observations_different_explanations():
    # Both explanations have residuals orthogonal to the common input.
    x = [-1, -1, 1, 1]
    z = [-1, 1, -1, 1]
    a = [2 * (i + j) for i, j in zip(x, z, strict=True)]
    b = [2 * i for i in x]
    # Complete the same pair with an ideal third observation in each model.
    assert scatter(a, b, x) == (4, 4)
    second = [i + j for i, j in zip(x, z, strict=True)]
    assert scatter(a, b, second) == (8, 0)
    assert sum(u * (v - u) for u, v in zip(second, b, strict=True)) == 0


def test_swap_and_plateau():
    # At positive input contrasts x=2 and x=3 an ideal clipped device
    # and a stuck device both report 1. At x=0 their responses differ.
    assert [min(x, 1) for x in (2, 3)] == [1, 1]
    assert min(0, 1) != 1
    # All three worlds give a 16-fold change in one isolated pairing.
    for drive, sensor, h, label in [
        ((4, 0, 0), (0, 0, 0), 0, "A0"),
        ((0, 0, 0), (4, 0, 0), 0, "S0"),
        ((0, 0, 0), (0, 0, 0), 4, "medium"),
    ]:
        data = bench(h, drive, sensor)
        assert data[0].reading == 4
        out = Rig(3, 3, data, 1, 1, 1).infer()
        for key in ("medium", "A0", "S0"):
            value = 4 if key == label else 0
            assert out[key] == ((value, value),)


def test_two_sided_envelope():
    from calibration.experimental_self_grounding.experiment import envelope

    assert envelope([-16, 16], (0, 1), (1, 4)) == "too variable"
    assert envelope([-16, 16], (0, 1), (1, 16)) == "unresolved"
    assert envelope([1, 1], (1, 256), (1, 4)) == "too flat"
    assert envelope([1, 1], (0, 256), (1, 4)) == "unresolved"
    assert envelope([1, 1], (1, 256), (0, 4)) == "unresolved"
    for ys in product(range(-3, 4), repeat=4):
        # Independent all-pairs form of the population variance test.
        score = sum((x - y) ** 2 for x, y in product(ys, repeat=2))
        expected = (
            "too flat"
            if score < 32
            else "too variable"
            if score > 128
            else "unresolved"
        )
        assert envelope(ys, (1, 1), (1, 2)) == expected
