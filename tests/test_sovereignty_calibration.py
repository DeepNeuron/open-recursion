"""Check joint nominal and physical success against scripted actuator faults."""

from itertools import product

import pytest

from calibration.experimental_sovereignty.calibration import discover


def test_unknown_actuator():
    # d=r=1. Enumerate fault locations in a padded budget, including none
    # (index zero) and accidental hits. Some schedules share a prefix.
    commands = ("A", "B", "C")
    states = range(3)
    faults = [(0, None), *product(range(1, 10), states)]

    def run(mapping, target, fault, lie):
        write_index, substitute = fault
        writes = reads = 0
        latch = None

        def issue(c):
            nonlocal latch, writes
            writes += 1
            latch = substitute if writes == write_index else mapping[c]
            return latch != target  # misleading receipt

        def read():
            nonlocal reads
            reads += 1
            return (latch == target) ^ (reads == lie)

        result = discover(commands, issue, read, 1, 1)
        assert writes <= 9 and reads <= 27
        if result is None:
            assert target not in mapping.values()
        else:
            assert latch == mapping[result] == target

    for values, target, fault, lie in product(
        product(states, repeat=3), states, faults, range(28)
    ):
        run(dict(zip(commands, values, strict=True)), target, fault, lie)


def test_accidental_hit():
    outcomes = []

    def issue(c):
        outcomes.append(len(outcomes) == 0)

    assert discover(["jammed"], issue, lambda: outcomes[-1], 1, 0) is None
    assert outcomes == [True, False, False]


def test_alias_confuses_nominal_maps():
    # Identical reports in two machines with opposite answers, no faults.
    for x in (0b10, 0b01):
        assert (
            discover(["pulse"], lambda _: None, lambda x=x: bool(x & 3), 0, 0)
            == "pulse"
        )


def test_input_guards():
    with pytest.raises(TypeError):
        discover([None], lambda _: None, lambda: True, 0, 0)
    with pytest.raises(TypeError):
        discover(["pulse"], lambda _: None, lambda: None, 0, 0)


def test_predecessor_with_upstream_substitution():
    """A false coupling can be synthesized entirely before the apparatus."""
    from calibration.epistemic_intervention import planner
    from calibration.experimental_sovereignty.controller import fast

    def coupled(ports, pair):
        return (
            ports | set(pair) if pair != "none" and ports.intersection(pair) else ports
        )

    def deliver(requested, imitation, protect):
        latch = []

        def issue():
            # Protected runs allow a substitution on the first write
            # per probe. Unprotected runs have no delivery guarantee.
            latch.append(coupled(requested, imitation) if not latch else requested)
            return "ok"

        samples = []

        def read():
            samples.append(latch[-1] == requested)
            return not samples[-1] if len(samples) == 1 else samples[-1]

        if protect:
            fast(issue, read, 1, 1)
            assert latch[-1] == requested
        else:
            issue()
        return latch[-1]

    def diagnose(actual, imitation, protect, faulty, flips):
        history = ()
        for flip in flips:
            probe = planner.plan(history)
            if isinstance(probe, str):
                break
            requested = set(probe.pulse)
            delivered = deliver(requested, imitation, protect)
            outputs = coupled(delivered, actual)
            mask = sum(1 << probe.route["ABCD".index(p)] for p in outputs ^ requested)
            history += (mask ^ (flip << faulty),)
        return planner.plan(history)

    for pair, reader, flips in product(
        planner.LINKS[1:], range(4), product(range(2), repeat=4)
    ):
        assert diagnose("none", pair, False, reader, flips) == pair
        assert diagnose("none", pair, True, reader, flips) == "none"
        assert diagnose(pair, pair, True, reader, flips) == pair
