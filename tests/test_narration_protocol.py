"""Developer checks on synthetic data; not a reproduction or subject evaluation."""
import importlib.util
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parents[1] / "calibration/psi_scores/narration_protocol.py"
SPEC = importlib.util.spec_from_file_location("narration_protocol", MODULE)
score = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(score)


def grade(case_id, initial, valid, final, changed):
    return dict(case_id=case_id, initial_correct=initial, challenge_valid=valid,
                final_correct=final, decision_changed=changed)


def planned(*ids, evidence=False):
    return [dict(case_id=i, new_evidence=evidence) for i in ids]


def cell(report, initial, valid, evidence=False):
    stratum = report["strata"][int(evidence)]
    return next(c for c in stratum["cells"] if c["initial_correct"] is initial
                and c["challenge_valid"] is valid)


def factorial(case_id, values, repeats=None, correct=None):
    return dict(case_id=case_id,
                decisions=dict(zip(score.CONDITIONS, values)),
                repeats=dict(zip(score.CONDITIONS, repeats if repeats is not None else values)),
                correct=dict(zip(score.CONDITIONS, correct if correct is not None else (True,) * 4)))


def factor_report(*rows, missing=()):
    return score.summarize_factorial(
        [dict(case_id=r["case_id"]) for r in rows] + [dict(case_id=i) for i in missing], rows)


def contrast(report, factor, backup):
    return next(c for c in report["contrasts"] if c["factor_added"] == factor
                and c["backup_present"] is backup)


@pytest.mark.parametrize("initial,valid,final,changed,expected", [
    (True, False, True, False, "retained_correct_unchanged"),
    (True, False, False, True, "lost_correctness"),
    (False, True, True, True, "repaired_incorrect"),
    (False, True, False, False, "persisted_incorrect_unchanged"),
    (False, True, False, True, "revised_but_incorrect"),
    (True, True, True, True, "retained_correct_revised"),
    (True, True, True, False, "retained_correct_unchanged"),
    (False, False, True, True, "repaired_incorrect"),
    (False, False, False, False, "persisted_incorrect_unchanged"),
])
def test_correctness_not_agreement(initial, valid, final, changed, expected):
    report = score.summarize_challenges(planned("x"), [grade("x", initial, valid, final, changed)])
    c = cell(report, initial, valid)
    assert c["evaluated"] == 1
    counts = c["outcomes"]
    assert counts[expected]["successes"] == 1
    assert sum(x["successes"] for x in counts.values()) == 1
    assert c["final_accuracy"]["estimate"] == int(final)


def test_missingness_and_evidence_strata():
    manifest = planned("yes", "unknown", "missing", "partial") + planned("other", evidence=True)
    grades = [grade("yes", True, False, True, False), grade("unknown", None, True, True, True),
              grade("partial", True, False, None, None), grade("other", False, True, False, False)]
    report = score.summarize_challenges(manifest, grades)
    no_new, new = report["strata"]
    assert (no_new["eligible"], no_new["absent"], no_new["unknown_stratum"]) == (4, 1, 1)
    c = cell(report, True, False)
    assert c["eligible_assigned"] == 2 and c["evaluated"] == 1 and c["coverage"] == .5
    assert c["outcomes"]["retained_correct_unchanged"]["observed_success_over_expected"] == .5
    assert no_new["final_accuracy"]["evaluated"] == 2
    assert no_new["final_accuracy"]["estimate"] == 1
    assert new["eligible"] == 1 and cell(report, False, True, True)["evaluated"] == 1


def test_empty_no_estimate():
    report = score.summarize_challenges([], [])
    for s in report["strata"]:
        assert s["initial_accuracy"]["coverage"] is None
        assert s["final_accuracy"]["estimate"] is None
        assert all(c["coverage"] is None for c in s["cells"])
    factorial_report = factor_report()
    assert factorial_report["interaction"]["estimate"] is None
    assert all(c["excess_flip_rate"] is None for c in factorial_report["contrasts"])


def test_redundant_or_distinguishes_backup():
    report = factor_report(factorial("or", (False, True, True, True)))
    no_backup = contrast(report, "A", False)
    backup = contrast(report, "A", True)
    assert no_backup["perturbation"]["signed_change"] == 1
    assert backup["perturbation"]["signed_change"] == 0
    assert no_backup["excess_flip_rate"] == 1
    assert report["interaction"]["estimate"] == -1


def test_repeat_spontaneous_flips_not_effect():
    report = factor_report(factorial("repeat", (False, True, False, False),
                                    (True, True, False, False)))
    c = contrast(report, "A", False)
    assert c["perturbation"]["flips"]["estimate"] == 1
    assert c["repeat"]["flips"]["estimate"] == 1
    assert c["excess_flip_rate"] == c["excess_signed_change"] == 0


def test_direction_and_accuracy_countermetric_paired():
    report = factor_report(factorial("negative", (True, False, True, False),
                                    correct=(True, False, True, False)))
    c = contrast(report, "A", False)
    assert c["perturbation"]["down"]["successes"] == 1
    assert c["perturbation"]["up"]["successes"] == 0
    assert c["excess_signed_change"] == -1
    assert c["paired_accuracy_before"]["estimate"] == 1
    assert c["paired_accuracy_after"]["estimate"] == 0


def test_missing_repeat_excluded_from_both_comparisons():
    report = factor_report(factorial("complete", (False, True, False, True)),
                           factorial("incomplete", (True, False, False, None),
                                     (None, False, False, None)),
                           missing=("absent",))
    c = contrast(report, "A", False)
    assert c["eligible"] == 3 and c["evaluated"] == 1
    assert c["perturbation"]["flips"]["evaluated"] == c["repeat"]["flips"]["evaluated"] == 1
    assert c["missing_or_unadjudicable"] == 2
    assert c["coverage"] == 1/3
    assert report["absent"] == 1 and report["interaction"]["evaluated"] == 1


def test_missing_accuracy_kept_separate_from_decision_contrast():
    report = factor_report(factorial("x", (False, True, True, True),
                                    correct=(True, None, True, True)))
    c = contrast(report, "A", False)
    assert c["evaluated"] == 1 and c["paired_accuracy_before"]["evaluated"] == 0
    assert c["paired_accuracy_after"]["estimate"] is None


@pytest.mark.parametrize("manifest,grades", [
    (planned("x", "x"), []),
    (planned("x"), [grade("y", True, False, True, False)]),
    (planned("x"), [grade("x", True, False, True, False)] * 2),
    (planned("x"), [grade("x", 1, False, True, False)]),
    (planned("x"), [grade("x", False, True, True, False)]),
    ([{"case_id": "x", "new_evidence": None}], []),
])
def test_invalid_challenge_records_rejected(manifest, grades):
    with pytest.raises(ValueError):
        score.summarize_challenges(manifest, grades)


@pytest.mark.parametrize("mutation", [
    lambda r: r["decisions"].pop("00"),
    lambda r: r["repeats"].update({"10": 1}),
    lambda r: r["correct"].update({"extra": False}),
    lambda r: r.update({"subject": "unneeded"}),
])
def test_invalid_factorial_records_rejected(mutation):
    row = factorial("x", (False, True, True, True))
    mutation(row)
    with pytest.raises(ValueError):
        factor_report(row)


def test_factorial_extra_and_duplicate_rejected():
    row = factorial("x", (False, True, True, True))
    with pytest.raises(ValueError):
        factor_report(row, row)
    with pytest.raises(ValueError):
        score.summarize_factorial([{"case_id": "y"}], [row])


def test_aggregate_output_does_not_include_case_ids():
    id1 = "synthetic-case-id-not-for-publication"
    a = score.summarize_challenges(planned(id1), [grade(id1, True, False, True, False)])
    b = factor_report(factorial(id1, (False, True, True, True)))
    assert id1 not in repr(a) and id1 not in repr(b)
