"""Negative controls, horizon checks and full archived record replay."""
from hashlib import sha256
from math import factorial

import pytest

from research.anabasis007 import audit, experiment as ex
from research.anabasis007.warning import warning


def records():
    return [audit.pinned(name) for name in audit.PINS]


def test_archive_and_registered_endpoints():
    plan, prefixes, full = records()
    result = audit.score(plan, prefixes, full)
    assert ex.canonical(result) == (ex.HERE/"report.json").read_text()
    assert len(result["settings"]) == 25
    assert sum(sum(x["runs"]) for x in full) == 8415052
    for f, row in zip(plan, result["settings"], strict=True):
        assert row["alarm"] == f["alarm"] == 5 and row["blind"] is None
        assert row["first_zero"] == row["integer_first"] == f["first_zero"]
        assert row["forecast_errors"] == 0 and row["all_move_errors"] == 8
        assert row["further_moves"] == row["case"][2] - 5 > 0


def test_early_limit_and_capacity_independence():
    for k in range(1, 21):
        for n in range(k):
            assert warning("1"*n+"0"*32, k, True) is None
        for n in [k, k+1, k+100]:
            assert warning("1"*n, k, False) is None
            assert warning("1"*n+"0", k, True) == k


def test_cycling_cannot_be_treated_as_progress():
    controls = audit.controls()
    assert controls["unbounded"] == controls["toggle"]
    assert controls["toggle"]["alarm"] is None
    assert controls["false_contract"]["trace"] == controls["toggle"]["trace"]
    assert controls["false_contract"]["alarm"] == 5
    assert controls["small_cap"]["alarm"] is None


def test_census_against_path_count():
    for k in range(1, 5):
        stats = audit.census(k)
        counts = stats["first_stall_counts"]
        assert sum(counts) + stats["all_moves"] == (2*k)**k
        for n, count in enumerate(counts):
            paths = factorial(k-1)//factorial(k-1-n)
            assert count == paths * k**(k-n) * 2**(k-n-1)


def test_integer_distance_by_explicit_grid():
    for width, _, n in ex.CASES[:-1]:
        pos = 0
        for i in range(n+1):
            step = 4 if pos < 4*n else 8
            new = min((pos, pos+step), key=lambda x: abs(x-pos-3))
            if new == pos:
                break
            pos = new
        assert i+1 == audit.integer_first(width, n)


def test_corruption_and_valid_counterevidence():
    plan, p, data = records()
    with pytest.raises(ValueError):
        audit.score(plan, p, data[:-1])
    with pytest.raises(ValueError):
        audit.score(plan, p, data[::-1])
    data[0]["runs"] = [5, 9]
    with pytest.raises(ValueError, match="digest"):
        audit.score(plan, p, data)
    data[0]["sha256"] = sha256(b"11111000000000").hexdigest()
    assert audit.score(plan,p,data)["settings"][0]["forecast_errors"] == 1
    p[0]["bits"] = "11110"
    with pytest.raises(ValueError, match="prefix"):
        audit.score(plan,p,data)


def test_reject_malformed_and_round_trip():
    for bits in ("000", "1111", "010100101", "10101010", "11000"):
        assert audit.decode(dict(runs=ex.rle(bits), sha256=sha256(bits.encode()).hexdigest()),
                            len(bits)) == bits
    for args in [("1?", 5, True), ("11", 0, True), ("11", True, True), ("11", 1, 1)]:
        with pytest.raises(ValueError):
            warning(*args)
