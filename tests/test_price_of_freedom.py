from research.parallax.price_of_freedom import incentives as m


def test_sham_and_external_check():
    # Idle, actual handoff, and a cheaper imitation with the same certificate.
    for cap in (0, 4, 8):
        assert not m.menu((0, 3, 1), (0, 1, 1), 2, cap, 0)
    assert m.menu((0, 3, 1), (0, 1, 2), 2, 4, 0)


def test_shared_evidence_can_still_work():
    # A more expensive imitation is harmless until the tolerance reaches its gap.
    assert m.menu((0, 1, 2), (0, 1, 1), 2, 3, 0)
    assert not m.menu((0, 1, 2), (0, 1, 1), 2, 3, 1)


def test_ties_are_failures():
    assert not m.guarantees([(6, False), (6, True)], 0)
    assert not m.guarantees([(6, False), (7, True)], 1)
    assert m.guarantees([(6, False), (8, True)], 1)


def test_delayed_transfer():
    assert m.prices(3, 5, 1, 1, 1, 0) == (7, 13, -1)
    assert m.prices(3, 5, 1, 1, 1, 2) == (9, 15, -1)
    assert m.prices(3, 5, 1, 0, 1, 0) == (4, 4, -1)


def test_capacity_and_zero_horizon():
    assert m.prices(3, 3, 1, 1, 1, 0) == (7, 7, 7)
    # Exactly two periods needed, but the first can still be underfilled.
    assert m.prices(3, 2, 2, 1, 1, 0) == (5, 6, -1)
    assert m.prices(4, 2, 2, 1, 1, 0) == (7, 7, 7)
    for h, c in [(2, 1), (0, 5), (5, 0)]:
        assert m.prices(3, h, c, 1, 1, 0) == (-1, -1, -1)


def test_schedules_and_earnings():
    paths = list(m.schedules(3, 5, 1))
    assert len(paths) == len(set(paths)) == 26
    assert m.net(max(paths), 3, 1, 1) == 3
    assert m.net(min(p for p in paths if p[-1] == 3), 3, 1, 1) == 9
    assert m.net(min(paths), 3, 1, 1) == 15
