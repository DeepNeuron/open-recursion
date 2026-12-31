"""Independent physical simulation and adversarial controls for pulse routing."""

from collections import defaultdict
from itertools import combinations, permutations, product

import pytest

from calibration.epistemic_intervention import planner as lab

IDS = "ABCD"
PAIRS = tuple(map("".join, combinations(IDS, 2)))
WORLDS = ("none", *PAIRS)
PROBES = tuple(
    lab.Probe("".join(p), r)
    for k in range(5)
    for p in combinations(IDS, k)
    for r in permutations(range(4))
)


def simulate(probe, world, broken=None, forced=False):
    """Clamp one raw reader to a Boolean value. Propagate OR before routing."""
    commanded = [s in probe.pulse for s in IDS]
    signal = commanded.copy()
    if world != "none":
        i, j = map(IDS.index, world)
        signal[i] = signal[j] = signal[i] or signal[j]
    result = 0
    for i, r in enumerate(probe.route):
        value = forced if r == broken else signal[i]
        if value != commanded[i]:
            result += 2**r
    return result


def test_clean_and_static_impossibility():
    assert len(PROBES) == 384
    for q in PROBES:
        for world in WORLDS:
            assert simulate(q, world) == q.residual(world)
        # With fixed routing, a bad reader at A can fake B's pulse in
        # the no-link world. A bad reader at B can hide A's pulse under AB.
        assert simulate(
            q, "none", q.route[0], "A" in q.pulse or "B" in q.pulse
        ) == simulate(q, "AB", q.route[1], "B" in q.pulse)


def test_adaptive_exhaustive():
    traces = defaultdict(set)
    prefixes = defaultdict(set)
    for w, r, forced in product(WORLDS, range(4), product((False, True), repeat=4)):
        h = ()
        for b in forced:
            q = lab.plan(h)
            if isinstance(q, str):
                break
            h += (simulate(q, w, r, b),)
            assert (w, r) in lab.remaining(h)
            if len(h) == 3:
                prefixes[h].add((w, r))
        assert lab.plan(h) == w
        traces[h].add(w)
    assert max(map(len, traces)) == 4
    assert all(len(v) == 1 for v in traces.values())
    unresolved = 0
    for h, live in prefixes.items():
        if len({w for w, r in live}) < 2:
            continue
        unresolved += 1
        assert set(lab.remaining(h)) == live
        for q in (lab.plan(h), lab.invent(h)):
            seen = {}
            for (w, r), bit in product(live, (False, True)):
                out = simulate(q, w, r, bit)
                assert seen.setdefault(out, w) == w
    assert unresolved == 14


def test_fixed_exhaustive():
    seen = {}
    for w, r, bits in product(WORLDS, range(4), product((False, True), repeat=5)):
        outputs = tuple(simulate(q, w, r, b) for q, b in zip(lab.FIXED, bits))
        assert seen.setdefault(outputs, w) == w


def test_no_three_round_tree_and_no_fixed_four():
    # Along the quiet path, any first two probes leave some pair activated
    # at most once. A single faulty reader hides that response. At the last
    # probe the no-link world can fake the one extra response. This argument
    # also covers adaptive choices of the last probe.
    patterns = {tuple(bool(simulate(q, w)) for w in PAIRS) for q in PROBES}
    assert len(patterns) == 8
    for p, q in product(patterns, repeat=2):
        assert any(not (a and b) for a, b in zip(p, q))
    # In any fixed four rounds, one pair shows up at most twice. Two
    # alternative faulty-reader identities can split those discrepancies.
    for seq in product(patterns, repeat=4):
        assert min(map(sum, zip(*seq))) <= 2


def test_fault_model_controls():
    # If the compromised identity can move, erase every extra bit under AB.
    h = ()
    for q in lab.FIRST:
        raw = simulate(q, "AB")
        r = raw.bit_length() - 1 if raw else 0
        h += (simulate(q, "AB", r, IDS[q.route.index(r)] in q.pulse),)
    assert h == (0, 0, 0)
    assert lab.plan(h) == "none"
    # The same failure occurs if pulses are blocked before propagation
    # and a shared mechanism can simply copy the commanded baseline.
    assert lab.plan((15,)) == "inconsistent"
    for invalid in ((True,), (-1,), (16,), (0,) * 5):
        with pytest.raises(ValueError):
            lab.plan(invalid)
    with pytest.raises(ValueError):
        lab.Probe("AB", (0, 0, 1, 2))
