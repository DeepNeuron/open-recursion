"""Independent finite checks for the four-slot experiment."""

from collections import Counter
from itertools import combinations, product

from research.hephaestus015 import commitment as c


def winners():
    return [(i, q, code) for i, q, code in c.designs() if min(c.counts(code)) == 8]


def test_complete_search_against_pairwise_distance():
    xyz = list(product((0, 1), repeat=3))
    records = [(x ^ y ^ z, y, z, y ^ z) for x, y, z in xyz]
    expected = set()
    for slot, column in product(range(4), product((0, 1), repeat=8)):
        rows = [r[:slot] + (v,) + r[slot + 1:] for r, v in zip(records, column)]
        if all(sum(a != b for a, b in zip(u, v)) >= 2 for u, v in combinations(rows, 2)):
            expected.add((slot, sum(v * 2**j for j, v in enumerate(column))))
    assert expected == {(1, 90), (1, 165), (2, 60), (2, 195), (3, 15), (3, 240)}
    assert {(i, q) for i, q, _ in winners()} == expected
    assert len({(i, q) for i, q, _ in c.designs()}) == 1024
    assert c.report()["best_copy_or_inversion"] == 4


def test_regret_bound_and_identity_tightness_all_designs():
    match = [[int(a == w) for a in range(8)] for w in range(8)]
    for _, _, code in c.designs():
        for slot in c.SLOTS:
            groups = c.cells(code, slot)
            assert sorted(w for g in groups for w in g) == list(c.WORLDS)
            assert c.optimum(groups, match) == len(groups)
            assert c.optimum(groups, [[1] for _ in c.WORLDS]) == 8


def test_nonbinary_payoffs_and_representative_policy():
    # Reward ticks from 0 through 17. Each group uses its first world's best action.
    rewards = [[(w * (a + 1) + a * a) % 18 for a in range(8)] for w in range(8)]
    full = sum(map(max, rewards))
    for _, _, code in c.designs():
        for slot in c.SLOTS:
            groups = c.cells(code, slot)
            policy = [rewards[g[0]].index(max(rewards[g[0]])) for g in groups]
            score = sum(sum(rewards[w][a] for w in g) for g, a in zip(groups, policy))
            assert full - (8 - len(groups)) * 17 <= score <= c.optimum(groups, rewards) <= full


def test_all_binary_tasks_against_x_pairs():
    assert c.counts(c.RAW) == (4, 8, 8, 8)
    assert len(c.cells(c.RAW)) == 8
    scores = Counter(8 - sum(target[i] != target[i + 4] for i in range(4))
                     for target in product((0, 1), repeat=8))
    assert c.prediction(c.RAW) == scores == {4: 16, 5: 64, 6: 96, 7: 64, 8: 16}
    for _, _, code in winners():
        assert c.prediction(code) == {8: 256}


def test_erasure_is_not_an_unannounced_flip():
    for _, _, code in winners():
        u, v, word = c.hidden_error(code)
        assert u != v
        assert all((word ^ c.record(code, w)).bit_count() == 1 for w in (u, v))


def test_fee_ties_and_preferences():
    # Compare total regret on eight equally weighted worlds including the fee.
    m = min(c.counts(c.RAW))
    assert m == 4
    hist = Counter(min(c.counts(code)) for _, _, code in c.designs())
    assert hist == {4: 370, 5: 336, 6: 264, 7: 48, 8: 6}
    for fee in range(9):
        best = min(8 - cells + fee for cells in hist)
        assert (best < 8 - m) == (fee < 4)
        assert (best == 8 - m) == (fee == 4)
        # A constant goal never earns back a positive fee.
        assert (8 - fee < 8) == (fee > 0)
