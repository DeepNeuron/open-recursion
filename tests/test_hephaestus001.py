"""Regression checks for weighted Steane separation and feedback."""
from collections import Counter
import json
from pathlib import Path

from research.hephaestus001 import experiment as e


def test_exact_replay():
    report = e.report()
    assert report == json.loads(Path(e.__file__).with_name("report.json").read_text())
    assert report["fixed"] == dict(price=9, feasible=64, panels=[
        [1, 4, 5], [2, 4, 6], [1, 6, 7]])
    assert report["protected"] == dict(price=19, feasible=8, panels=[[1, 2, 4, 5, 6, 7]])
    assert report["feedback_by_syndrome"] == [14] * 7
    assert report["no_loss_by_syndrome"] == [9] * 7
    assert report["policy_cost_by_loss"] == {"0": 9, "1": 11, "6": 13, "7": 14}


def test_blind_panels_match_even_with_exact_frequencies():
    a, b = list(e.shots(1)), list(e.shots(2))
    assert len(a) == 56 and len(b) == 168
    assert len(e.A) == len(e.B) == 56 and e.A.isdisjoint(e.B)
    for m in e.MASKS:
        if not e.support(a, m).isdisjoint(e.support(b, m)):
            assert Counter((e.syndrome(y), y & m) for y in a * 3) == Counter(
                (e.syndrome(y), y & m) for y in b)


def test_erasing_a_shared_site_breaks_two_cheap_lines():
    assert e.channels(107) == [1, 2, 4, 6, 7]
    assert 32 in e.A and 20 in e.B and e.syndrome(32) == e.syndrome(20) == 6
    assert 32 & (107 ^ 32) == 20 & (107 ^ 32) == 0
    assert e.cost(107) == 14


def test_unit_prices_recover_channel_counts():
    unit = (1,) * 7
    normal, robust = e.fixed(unit)
    assert [normal["price"], robust["price"]] == [3, 6]
    assert len(normal["panels"]) == len(robust["panels"]) == 7
    assert e.adaptive(unit) == [5] * 7


def test_syndrome_is_part_of_the_instrument():
    # Withholding the syndrome breaks the recommended triple.
    assert {y & 97 for y in e.A} == {y & 97 for y in e.B}
    assert e.support(e.A, 97).isdisjoint(e.support(e.B, 97))


def test_ordered_line_reduction_against_raw_adaptive_search():
    from research.hephaestus001 import tariff

    for prices in [e.PRICES, (1,) * 7, (1, 2, 3, 5, 8, 13, 21),
                   (1, 1, 1, 1, 1, 50, 50), (0, 7, 0, 3, 1, 2, 4)]:
        assert len(list(tariff.plans(prices))) == 42
        plan = tariff.best(prices)
        assert [plan["worst"]] * 7 == e.adaptive(prices)
        for j, repair in enumerate(plan["repairs"]):
            used = list(plan["order"][:j])
            lost = repair["erased"]
            assert lost == plan["order"][j]
            observed = used + repair["read"]
            assert lost not in observed and len(observed) == len(set(observed))
            assert set(repair["decode"]) <= set(observed)
            mask = sum(1 << (i-1) for i in repair["decode"])
            assert e.support(e.A, mask).isdisjoint(e.support(e.B, mask))
            assert repair["cost"] == sum(prices[i-1] for i in observed + [lost])
