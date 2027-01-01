from itertools import combinations, product

import pytest

from research.parallax.exteriority.checker import CYCLE, OLD, conflict, discover, fits


def test_no_three_pairwise_conflicts_but_three_profiles_needed():
    assert all(any(not conflict(x, y) for x, y in combinations(triple, 2))
               for triple in combinations(CYCLE, 3))
    expansion = discover(OLD, CYCLE)
    assert len(expansion.extra) == 3
    assert not expansion.forced
    assert all(any(fits(r, p) for p in expansion.extra) for r in CYCLE)
    assert expansion == discover(OLD[::-1], CYCLE[::-1] + CYCLE + ("?????", "11111"))


def test_two_disjoint_optima_and_no_shorter_completion():
    candidates = ["".join(p) for p in product("01", repeat=5) if "".join(p) not in OLD]

    def covers(palette):
        return all(any(fits(r, p) for p in palette) for r in CYCLE)

    assert not any(covers(pair) for pair in combinations(candidates, 2))
    optima = [c for c in combinations(candidates, 3) if covers(c)]
    assert len(optima) == 120
    assert any(set(optima[0]).isdisjoint(c) for c in optima)


def test_every_single_erasure_and_systematic_erasure():
    for i, row in enumerate(CYCLE):
        for p, bit in enumerate(row):
            if bit != "?":
                less = (*CYCLE[:i], row[:p] + "?" + row[p + 1:], *CYCLE[i + 1:])
                assert len(discover(OLD, less).extra) == 2
    masked = tuple(r.replace("0", "?") for r in CYCLE)
    assert not discover(OLD, masked).extra
    assert discover(OLD, ("10100", *CYCLE[1:])).forced == ("10100",)


def test_parsimony_can_force_a_profile_that_data_alone_do_not():
    result = discover(("00",), ("1?", "?1"))
    assert result.extra == ("11",)
    assert result.forced == ()
    assert fits("1?", "10") and fits("?1", "01")


def test_unknowns_and_old_rows_are_free():
    assert not discover(("00",), ()).extra
    assert not discover(("00", "11"), ("?0", "?1", "??")).extra
    assert discover(("00",), ("?1",)).extra == ("01",)


@pytest.mark.parametrize("old,rows", [
    ((), ()), (("",), ()), (("0?",), ()), (("0", "10"), ()),
    (("00",), ("?",)), (("00",), ("1x",)),
])
def test_reject_malformed(old, rows):
    with pytest.raises(ValueError):
        discover(old, rows)


def test_recombination_is_weaker_than_a_new_primitive():
    # The old signatures already distinguish both probes. A new response
    # profile is needed, but no new distinction between probes is needed.
    result = discover(("01",), ("10",))
    assert result.forced == ("10",)
    assert len(set(result.labels)) == 1

    # Two rows can use a single new profile, yet old signatures cannot
    # distinguish the two probes, even under arbitrary recoding.
    result = discover(("00",), ("10", "1?"))
    assert len(result.extra) == 1
    assert len(set(result.labels)) == 2


def test_cycle_needs_three_labels_and_masking_removes_need():
    labels = discover(OLD, CYCLE).labels
    assert len(set(labels)) == 3
    assert all(labels[i] != labels[(i + 1) % 5] for i in range(5))
    masked = tuple(r.replace("0", "?") for r in CYCLE)
    assert len(set(discover(OLD, masked).labels)) == 1


def test_direct_enumeration():
    from research.parallax.exteriority.challenge import audit

    assert audit() == 14616
