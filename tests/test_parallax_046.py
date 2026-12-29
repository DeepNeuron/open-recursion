"""All entries below are synthetic. No human or model evaluation."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib

import pytest
import yaml

from calibration.hermes_desk.p046 import protocol as p
from calibration.hermes_desk.p046.examples import worked


def visit(i, w, n):
    return p.Visit(p.order(i)[w], (-100, 5, 1440, 10080)[w], True,
                   tuple((1, 0, int(j < n), 1, 1, 0, 1) for j in range(4)))


def panel(a=1, b=1, c=2):
    return {(i, arm): tuple(visit(i, w, n) for w, n in enumerate((1, 3, 2, final)))
            for i in range(24) for arm, final in zip("ABC", (a, b, c))}


def test_balanced_parallel_forms():
    orders = [p.order(i) for i in range(24)]
    assert all(sorted(x) == list("1234") for x in orders)
    assert all(Counter(col) == dict.fromkeys("1234", 6) for col in zip(*orders))
    assert Counter(a+b for row in orders for a, b in zip(row, row[1:])) == {
        a+b: 6 for a in "1234" for b in "1234" if a != b}
    assert p.DIMENSIONS == ("trace", "math", "causal", "alternative",
                            "verify", "repair", "scope")


def test_only_correct_form_unaided_in_window_counts():
    for w, lo, hi in ((1, 0, 10), (2, 1320, 1560), (3, 9360, 10800)):
        v = visit(0, w, 3)
        for t in (lo, hi):
            assert p.vector(0, w, replace(v, minute=t)) == (4, 0, 3, 4, 4, 0, 4)
        for t in (lo-1, hi+1):
            assert p.vector(0, w, replace(v, minute=t)) is None
        for flag in (False, None, 1, "yes"):
            assert p.vector(0, w, replace(v, unaided=flag)) is None
        assert p.vector(0, w, replace(v, form="1")) is None
    assert p.vector(0, 0, replace(visit(0, 0, 1), minute=0)) is None


@pytest.mark.parametrize("marks", [(), ((0,)*7,)*3, ((0,)*6,)*4, ((1,)*8,)*4,
                                   ((True,)*7,)*4, ((2,)*7,)*4, ((-1,)*7,)*4])
def test_bad_marks_fail(marks):
    with pytest.raises(ValueError):
        p.vector(2, 0, replace(visit(2, 0, 1), marks=marks))


def test_learning_and_retention_can_have_opposite_signs():
    v = panel()[2, "C"]
    assert p.change(2, v, 0, 3) == (0, 0, 1, 0, 0, 0, 0)
    assert p.change(2, v, 1, 3) == (0, 0, -1, 0, 0, 0, 0)
    assert p.change(2, v, 1, 2)[2] == -1
    assert p.change(2, v[:1]+(None,)+v[2:], 1, 3) is None
    with pytest.raises(ValueError):
        p.change(2, v, 3, 0)


def test_exact_against_exhaustive_relabeling_with_ties():
    for ds in product((-2, 0, 1), repeat=4):
        hits = sum(sum(a*b for a, b in zip(ds, signs)) >= sum(ds)
                   for signs in product((-1, 1), repeat=len(ds)))
        assert p.exact_tail(ds) == F(hits, 16)
    assert p.exact_tail([0]*24) == 1
    assert p.exact_tail([1]*24) == F(1, 2**24)


def test_joint_claim_requires_two_comparisons_and_practical_threshold():
    assert p.primary(panel())[0] == "meets both thresholds"
    for a, b in ((2, 1), (1, 2), (2, 2), (4, 4)):
        assert p.primary(panel(a, b))[0] == "thresholds unmet"
    data = panel()
    for i in range(12):
        data[i, "C"] = data[i, "A"]
    assert p.primary(data)[0] == "meets both thresholds"
    data[12, "C"] = data[12, "A"]
    state, out = p.primary(data)
    assert out["A"].p == F(1, 2048) and state == "thresholds unmet"
    # Three large wins and 21 ties meet the size criterion alone.
    data = panel(0, 0, 4)
    for i in range(21):
        data[i, "C"] = data[i, "A"]
    state, out = p.primary(data)
    assert out["B"] == p.Contrast(F(1, 2), F(1, 2), 24, F(1, 8))
    assert state == "thresholds unmet"


def test_incomplete_preserves_denominator_and_both_sides_of_interval():
    data = panel()
    data[0, "C"] = data[0, "C"][:3]+(None,)
    data[0, "A"] = data[0, "A"][:3]+(None,)
    state, out = p.primary(data)
    assert state == "incomplete"
    assert out["A"] == p.Contrast(F(19, 24), F(27, 24), 23, None)
    assert out["B"] == p.Contrast(F(22, 24), F(26, 24), 23, None)
    data[0, "B"] = (None,)+data[0, "B"][1:]
    with pytest.raises(ValueError):
        p.primary(data)
    del data[0, "B"]
    with pytest.raises(ValueError):
        p.primary(data)


def test_aid_contamination_and_shared_practice_do_not_count_as_retention():
    data = panel()
    for i, arm in data:
        v = data[i, arm]
        data[i, arm] = v[:2]+(None, v[3])
    assert p.primary(data)[0] == "meets both thresholds"
    v = data[0, "A"]
    data[0, "A"] = v[:3]+(replace(v[3], unaided=False),)
    state, out = p.primary(data)
    assert state == "incomplete" and out["A"].p is None and out["B"].passes


def test_baseline_adjustment_and_dimension_isolation():
    data = panel()
    for i in range(24):
        v = data[i, "C"]
        data[i, "C"] = (visit(i, 0, 2),)+v[1:]
    assert p.primary(data)[1]["B"].p == 1
    for i, arm in data:
        v = data[i, arm]
        data[i, arm] = v[:3]+(replace(v[3], marks=tuple(
            (0, 0, r[2], 0, 0, 0, 0) for r in v[3].marks)),)
    assert p.primary(data)[1]["B"].p == 1


def test_teaching_key():
    assert worked() == (((F(1, 2), F(1, 2)), (F(3, 4), F(7, 8))),
                        ((2, 2), (3, 2)), ((9, 9), (3, 9)), ((1, 1), (1, 2)))


def test_preregistered_design_bytes():
    root = Path(__file__).resolve().parents[1]
    directory = Path(p.__file__).parent
    pre = yaml.safe_load((root/"prereg/PRE-4646.yaml").read_text())
    hyp = yaml.safe_load((root/"hypotheses/H-4646.yaml").read_text())
    assert hyp["prereg"] == [pre["id"]] and pre["hypothesis"] == hyp["id"]
    manifest = (directory/"design.sha256").read_bytes()
    assert hashlib.sha256(manifest).hexdigest() == pre["evaluation_data_sha256"]
    names = []
    for row in manifest.decode().splitlines():
        digest, name = row.split("  ")
        names.append(name)
        assert hashlib.sha256((directory/name).read_bytes()).hexdigest() == digest
    assert names == ["protocol.py", "examples.py", "STUDY.md", "ASSESSMENT.md"]
