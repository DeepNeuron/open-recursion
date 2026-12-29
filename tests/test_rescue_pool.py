from research.parallax.rescue_pool import ledger as pool


def test_small_seed_can_revolve():
    plans = list(pool.paths(3, 5, 3))
    assert len(plans) == 35
    assert pool.prices(plans, 1, 2, 2, 0) == (2, 6)
    assert pool.prices(plans, 1, 2, 2, 1) == (3, 6)
    assert list(pool.balances((1, 0, 1, 1, 0), 1, 2, 2)) == [0, -2, -1, -2, -2, 1]


def test_interruption_and_default_differ():
    path = (1, 0, 1, 1, 0)
    for t in range(6):
        halted = list(pool.balances(path, 1, 2, 2, stop=t))
        assert min(halted) >= -2 and halted[-1] >= 0
    # Even with all setups complete, missing the last receipts breaks repayment.
    assert list(pool.balances(path, 1, 2, 2, default=4))[-1] == -5


def test_no_seed_and_no_future_cohort():
    assert pool.prices([(1, 0)], 0, 9, 1, 0) == (1, 1)
    assert pool.prices([(1, 0)], 0, 9, 0, 0) == (0, 0)
    assert pool.prices([(1,)], 0, 9, 0, 0) == (-1, -1)
    assert pool.prices(list(pool.paths(3, 2, 1)), 0, 9, 0, 0) == (-1, -1)


def test_no_subsidy_or_double_count():
    for pledge in (0, 1, 2):
        assert pool.prices([(1, 0, 0)], 2, pledge, 0, 0) == (-1, -1)
    # Contributions cover replacement and setup but leave no strict margin.
    assert pool.prices([(1, 0, 0)], 2, 3, 2, 0) == (-1, -1)


def test_tie_and_tolerance():
    assert pool.prices([(1, 0, 0)], 1, 2, 1, 0) == (1, 1)
    assert pool.prices([(1, 0, 0)], 1, 2, 1, 1) == (-1, -1)


def test_approval_cannot_extend_to_arbitrary_late_spending():
    assert list(pool.balances((0, 0, 0, 0, 3), 1, 2, 2))[-1] == -6
    assert list(pool.balances((3, 0, 0, 0, 0), 1, 2, 2))[-1] == 6
