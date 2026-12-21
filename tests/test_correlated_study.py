"""Synthetic controls for ADR-0006. No collected answers or held-out data."""
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from calibration.correlated_review.study import ARMS, FIRST, RULES, SIBLINGS, main, study


@pytest.fixture
def fixture():
    families, ledger = [], []
    for i, (rule, diff, focal, _) in enumerate(product(RULES, (-1, 1), ("A1", "B1"), range(2))):
        name = f"x{i:02d}"
        families.append(dict(id=name, truth=10, claim=10 + diff, rule=rule, focal=focal))
        for sibling in SIBLINGS:
            wrong = {"misleading"} if sibling == "clean" else {*FIRST, "bare", "reread"}
            for slot in FIRST + ARMS:
                value = 10 + diff if slot in wrong else 10
                ledger.append([f"{name}/{sibling}/{slot}", "reported", str(value)])
    return {"salt": "ab" * 32, "families": families}, ledger


def replace(ledger, name, status, value=None):
    row = next(r for r in ledger if r[0] == name)
    row[1:] = [status, value]


def test_positive_control_counts_and_clean_harm(fixture):
    report = study(*fixture, completed=True)
    assert report["coverage"]["accounted_once"] == 384
    assert report["primary"]["wins"] == 24
    assert report["altered"]["overall"]["mean_cited_minus_bare"] == report["primary"]["mean"] == 1
    assert report["primary"]["interval"] == [1, 1]
    assert report["primary"]["interpretation"] == "supports"
    clean = report["clean"]["overall"]["initially_correct"]
    assert clean["count"] == clean["arms"]["misleading"]["spoiled"] == 24
    assert clean["arms"]["reread"]["spoiled"] == 0
    altered = report["altered"]["overall"]
    assert altered["shared_misses"]["arms"]["cited"]["repaired"] == 24
    assert altered["across"]["same_wrong"] == altered["across"]["usable"] == 96
    assert altered["within"]["both_wrong_rate"] == 1
    assert altered["slots"]["bare"]["correct"] == 0
    assert report["clean"]["by_rule"]["cutoff"]["planned"] == 8
    assert report["altered"]["by_focal"]["B1"]["planned"] == 12


def test_by_pair_distinguishes_opposite_patterns_hidden_by_pooling(fixture):
    plan, ledger = fixture
    summaries = []
    for answers in [("031", "31", "32", "33"), ("32", "33", "031", "31")]:
        for family in plan["families"]:
            for slot, answer in zip(FIRST, answers):
                replace(ledger, f"{family['id']}/altered/{slot}", "reported", answer)
        pooled = study(plan, ledger, completed=True)
        detailed = study(plan, ledger, completed=True, by_pair=True)
        assert "by_pair" not in pooled["altered"]["overall"]
        assert detailed["primary"] == pooled["primary"]
        assert detailed["altered"]["overall"]["within"]["same_wrong_rate"] == 0.5
        summaries.append((pooled, detailed["altered"]["overall"]["by_pair"]))
    (left, a), (right, b) = summaries
    assert left == right
    assert (a["A1-A2"]["same_wrong"], a["B1-B2"]["same_wrong"]) == (24, 0)
    assert (b["A1-A2"]["same_wrong"], b["B1-B2"]["same_wrong"]) == (0, 24)


def test_by_pair_denominators_and_groups(fixture):
    plan, ledger = fixture
    replace(ledger, "x00/altered/A2", "reported", "10 units")
    replace(ledger, "x01/altered/B2", "failed")
    replace(ledger, "x02/altered/B2", "reported", "18")
    replace(ledger, "x03/altered/A1", "reported", "10")
    report = study(plan, ledger, completed=True, by_pair=True)
    overall = report["altered"]["overall"]["by_pair"]
    assert overall["A2-B2"] == dict(planned=24, usable=22, both_wrong=22, same_wrong=21,
                                    both_wrong_rate=1, same_wrong_rate=21 / 22)
    assert overall["A1-B1"]["both_wrong_rate"] == 23 / 24
    assert report["altered"]["by_rule"]["replacement"]["by_pair"]["A2-B2"]["usable"] == 6
    assert report["altered"]["by_focal"]["A1"]["by_pair"]["A2-B2"]["usable"] == 10
    groups = {"within": ("A1-A2", "B1-B2"), "across": ("A1-B1", "A1-B2", "A2-B1", "A2-B2")}
    for sibling in SIBLINGS:
        s = report[sibling]
        for group in [s["overall"], *s["by_rule"].values(), *s["by_focal"].values()]:
            for kind, names in groups.items():
                for key in ("planned", "usable", "both_wrong", "same_wrong"):
                    assert sum(group["by_pair"][name][key] for name in names) == group[kind][key]


def test_by_pair_respects_the_scoring_gate(fixture):
    plan, ledger = fixture
    with pytest.raises(ValueError, match="by_pair"):
        study(plan, ledger, completed=True, by_pair="false")
    replace(ledger, "x23/altered/cited", "unrun")
    failed = study(plan, ledger, completed=True, by_pair=True)
    assert failed == study(plan, ledger, completed=True)
    assert "clean" not in failed and "altered" not in failed


def test_by_pair_cli_missing_and_failed_runs(command, capsys):
    args, (_, responses) = command
    ledger = json.loads(responses.read_bytes())
    for i in range(24):
        replace(ledger, f"x{i:02d}/clean/A2", "failed")
    responses.write_text(json.dumps(ledger))
    assert main(args + ["--by-pair"]) == 0
    pairs = json.loads(capsys.readouterr().out)["clean"]["overall"]["by_pair"]
    assert pairs["A1-A2"] == dict(planned=24, usable=0, both_wrong=0, same_wrong=0,
                                  both_wrong_rate=None, same_wrong_rate=None)
    assert pairs["A1-B1"]["same_wrong_rate"] == 0
    assert main(args[:-1] + ["failed-execution", "--by-pair"]) == 1
    failed = json.loads(capsys.readouterr().out)
    assert failed["primary"] is None and "clean" not in failed and "altered" not in failed


def test_seeded_interval_is_paired_stratified_and_order_invariant(fixture):
    plan, ledger = fixture
    for i in range(24):
        if i % 2 == 0:
            replace(ledger, f"x{i:02d}/altered/bare", "reported", "10")
            replace(ledger, f"x{i:02d}/altered/cited", "reported", "9")
    primary = study(plan, ledger, completed=True)["primary"]
    assert primary["interval"] == [-10 / 24, 10 / 24]
    assert primary["wins"] == primary["losses"] == 12
    assert primary["interpretation"] == "inconclusive"
    plan["families"].reverse()
    assert study(plan, ledger[::-1], completed=True)["primary"] == primary
    # A mix of constant cells should have no bootstrap spread.
    for row in ledger:
        name, sibling, arm = row[0].split("/")
        if sibling == "altered" and arm in ("bare", "cited"):
            row[2] = "10" if (int(name[1:]) < 12) == (arm == "bare") else "9"
    assert study(plan, ledger, completed=True)["primary"]["interval"] == [0, 0]


def test_negative_control_and_no_shared_miss(fixture):
    plan, ledger = fixture
    for row in ledger:
        if row[0].endswith(("/A1", "/bare")):
            row[2] = "10"
        elif row[0].endswith("/cited"):
            row[2] = "11"
    report = study(plan, ledger, completed=True)
    assert report["primary"]["interpretation"] == "against"
    assert report["primary"]["losses"] == 24
    assert report["altered"]["overall"]["shared_misses"]["arms"]["cited"]["rate"] is None


def test_failure_and_malformed_answers_keep_the_planned_denominator(fixture):
    plan, ledger = fixture
    replace(ledger, "x00/altered/A1", "reported", "10 units")
    for arm in ARMS:
        replace(ledger, "x00/altered/" + arm, "unrun")
    replace(ledger, "x01/altered/cited", "failed")
    replace(ledger, "x01/clean/misleading", "failed")
    report = study(plan, ledger, completed=True)
    assert report["unusable"]["x00/altered/A1"] == "malformed"
    assert report["coverage"]["status_counts"]["unrun"] == 4
    assert report["primary"]["ties"] == 2
    assert report["primary"]["mean"] == 22 / 24
    altered = report["altered"]["overall"]
    assert altered["across"]["usable"] == 94
    assert altered["shared_misses"]["arms"]["cited"]["unusable"] == 1
    assert altered["slots"]["A1"]["unusable"] == 1
    harm = report["clean"]["overall"]["initially_correct"]["arms"]["misleading"]
    assert (harm["spoiled"], harm["unusable"]) == (23, 1)


def test_all_attempts_failed_is_no_pair_evidence(fixture):
    plan, ledger = fixture
    for row in ledger:
        row[1:] = ["failed" if row[0].split("/")[-1] in FIRST else "unrun", None]
    report = study(plan, ledger, completed=True)
    assert report["primary"]["ties"] == 24
    assert report["primary"]["interpretation"] == "inconclusive"
    assert report["clean"]["overall"]["within"]["both_wrong_rate"] is None


@pytest.mark.parametrize("flag", ["failed-execution", "false", 1, None])
def test_python_caller_must_supply_a_boolean_completion_flag(fixture, flag):
    with pytest.raises(ValueError, match="completed"):
        study(*fixture, completed=flag)


def test_no_inference_for_partial_or_inconsistent_data(fixture):
    plan, ledger = fixture
    extra = ["other", "reported", "13"]
    for bad in [ledger[1:], ledger + [ledger[0]], ledger + [extra]]:
        out = study(plan, bad, completed=True)
        assert out["primary"] is None and out["issues"]
        assert "clean" not in out and "altered" not in out


def test_inconsistent_ledger_preserves_known_issues_and_unusable_slots(fixture, monkeypatch):
    plan, ledger = fixture
    replace(ledger, "x00/clean/A2", "withheld")
    replace(ledger, "x00/altered/cited", "reported", "10 units")
    replace(ledger, "x01/clean/B2", "failed")
    replace(ledger, "x01/altered/bare", "unrun")
    ledger.pop()
    ledger.extend([["x00/clean/B1", "failed", None], ["other", "failed", None]])

    def forbidden(*args, **kwargs):
        pytest.fail("an inconsistent ledger must not be scored")

    monkeypatch.setattr("calibration.correlated_review.study.score_case", forbidden)
    out = study(plan, ledger, completed=False)
    assert out == study(plan, ledger[::-1], completed=False)
    assert out["primary"] is None and "clean" not in out and "altered" not in out
    schedule_issue = "x01/altered/unexpected unrun slot"
    assert out["issues"] == ["inconsistent ledger", "failed execution", "withheld data", schedule_issue]
    assert out["unusable"] == {
        "x00/clean/A2": "withheld", "x00/altered/cited": "malformed",
        "x01/clean/B2": "failed", "x01/altered/bare": "unrun",
    }
    assert study(plan, ledger, completed=True)["issues"] == ["inconsistent ledger", "withheld data", schedule_issue]


@pytest.mark.parametrize("gap", ["missing", "duplicate", "extra"])
def test_coverage_problem_does_not_hide_known_schedule_errors(fixture, gap):
    plan, ledger = fixture
    replace(ledger, "x00/clean/A1", "failed")  # Revisions were still reported.
    replace(ledger, "x23/altered/A2", "unrun")  # First passes must be attempted.
    if gap == "missing":
        ledger.pop()
    elif gap == "duplicate":
        ledger.append(ledger[-1])
    else:
        ledger.append(["other", "reported", "10"])

    out = study(plan, ledger, completed=True)
    assert out["issues"] == [
        "inconsistent ledger",
        "x00/clean/unusable focal requires four unrun revisions",
        "x23/altered/unexpected unrun slot",
    ]
    assert out["primary"] is None and "clean" not in out and "altered" not in out


@pytest.mark.parametrize("duplicate", [False, True])
def test_schedule_never_guesses_a_focal_or_revision_status(fixture, duplicate):
    plan, ledger = fixture
    replace(ledger, "x00/clean/bare", "unrun")
    replace(ledger, "x01/clean/A1", "failed")
    for arm in ARMS:
        replace(ledger, f"x01/clean/{arm}", "unrun")
    unknown = {"x00/clean/A1", "x01/clean/cited"}
    if duplicate:
        ledger.extend([[slot, "reported", "10"] for slot in sorted(unknown)])
    else:
        ledger = [row for row in ledger if row[0] not in unknown]

    for rows in (ledger, ledger[::-1]):
        assert study(plan, rows, completed=True)["issues"] == ["inconsistent ledger"]


def test_extra_and_duplicate_rows_do_not_establish_withholding(fixture):
    plan, ledger = fixture
    ledger.extend([["x00/clean/A2", "withheld", None], ["other", "withheld", None]])
    out = study(plan, ledger, completed=True)
    assert out["issues"] == ["inconsistent ledger"]
    assert out["unusable"] == {}


@pytest.mark.parametrize("slot, status", [
    (None, None),  # Operator declared failure despite a complete ledger.
    ("x00/clean/A2", "withheld"),
    ("x23/altered/cited", "unrun"),
    ("x23/altered/B1", "failed"),  # Unusable focal with revisions on file.
])
def test_invalid_run_keeps_diagnostics_without_partial_scores(fixture, slot, status):
    plan, ledger = fixture
    if slot:
        replace(ledger, slot, status)
    report = study(plan, ledger, completed=slot is not None)
    assert report["primary"] is None and report["issues"]
    assert report["coverage"]["accounted_once"] == 384
    assert report["unusable"] == ({slot: status} if slot else {})
    assert "clean" not in report and "altered" not in report


def test_reject_bad_slot_and_unbalanced_plan(fixture):
    plan, ledger = fixture
    with pytest.raises(ValueError):
        study(plan, [["x", "failed", "10"]], completed=True)
    plan["families"][0]["focal"] = "B1"
    with pytest.raises(ValueError, match="two families"):
        study(plan, ledger, completed=True)


@pytest.fixture
def command(fixture, tmp_path):
    plan, ledger = fixture
    p, l = tmp_path / "plan", tmp_path / "ledger"
    p.write_text(json.dumps(plan))
    l.write_text(json.dumps(ledger))
    args = [str(p), str(l), "--plan-sha256", hashlib.sha256(p.read_bytes()).hexdigest(),
            "--run-status", "completed"]
    return args, (p, l)


@pytest.mark.parametrize("index,label", [(0, "plan"), (1, "responses")])
@pytest.mark.parametrize("kind", ["missing", "pipe"])
def test_file_error_names_input_before_reporting(command, tmp_path, index, label, kind):
    args, _ = command
    path = tmp_path / "input"
    if kind == "pipe":
        if not hasattr(os, "mkfifo"):
            pytest.skip("named pipes unavailable")
        os.mkfifo(path)
    args[index] = str(path)
    result = subprocess.run(
        [sys.executable, "-m", "calibration.correlated_review.study", *args],
        cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=5,
    )
    assert result.returncode == 2 and not result.stdout
    assert f"{label}:" in result.stderr.splitlines()[-1]
    if kind == "pipe":
        assert "regular file" in result.stderr


@pytest.mark.parametrize("index,label", [(0, "plan"), (1, "responses")])
@pytest.mark.parametrize("suffix", [os.sep, os.sep + "."])
def test_directory_suffix_cannot_select_a_regular_file(command, capsys, index, label, suffix):
    args, paths = command
    args.extend(["--responses-sha256", hashlib.sha256(paths[1].read_bytes()).hexdigest()])
    args[index] += suffix
    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert f"{label}:" in output.err.splitlines()[-1]


@pytest.mark.parametrize("matches,message", [
    (False, "plan differs from commitment"),
    (True, "invalid or repeated family ID"),
])
def test_invalid_family_is_rejected_before_reading_responses(command, capsys, matches, message):
    args, (plan, ledger) = command
    data = json.loads(plan.read_bytes())
    families = data["families"]
    families[-1]["id"] = families[0]["id"]
    plan.write_text(json.dumps(data))
    ledger.unlink()

    if matches:
        args[args.index("--plan-sha256") + 1] = hashlib.sha256(plan.read_bytes()).hexdigest()
    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert message in output.err.splitlines()[-1]


@pytest.mark.parametrize("index,label", [(0, "plan"), (1, "responses")])
@pytest.mark.parametrize("kind", ["syntax", "nesting", "shape"])
def test_json_input_error_is_not_a_failed_study(command, capsys, index, label, kind):
    args, paths = command
    raw = {"syntax": b"[", "nesting": b"[" * 20000 + b"]" * 20000, "shape": b"[[]]"}[kind]
    paths[index].write_bytes(raw)
    if index == 0:
        args[args.index("--plan-sha256") + 1] = hashlib.sha256(raw).hexdigest()

    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert label in output.err.splitlines()[-1]


def test_cli_checks_exact_plan_bytes(command, capsys):
    args, (p, l) = command
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["primary"]["wins"] == 24
    l.write_text("[]")
    assert main(args) == 1
    p.write_bytes(p.read_bytes() + b"\n")
    with pytest.raises(SystemExit) as err:
        main(args)
    assert err.value.code == 2


def test_optional_response_digest_checks_the_bytes_used_for_scoring(command, capsys):
    args, paths = command
    ledger = paths[1]
    original = ledger.read_bytes()
    digest = hashlib.sha256(original).hexdigest()
    assert main(args) == 0
    baseline = json.loads(capsys.readouterr().out)
    assert "responses_sha256" not in baseline
    checked = [*args, "--responses-sha256", digest]
    assert main(checked) == 0
    assert json.loads(capsys.readouterr().out) == {**baseline, "responses_sha256": digest}

    args[-1] = "failed-execution"
    assert main([*args, "--responses-sha256", digest]) == 1
    failed = json.loads(capsys.readouterr().out)
    assert failed["responses_sha256"] == digest and failed["primary"] is None

    rows = json.loads(original)
    rows[0][2] = "changed answer"
    for different in (json.dumps(rows).encode(), original + b"\n", b"not JSON"):
        ledger.write_bytes(different)
        with pytest.raises(SystemExit) as exc:
            main(checked)
        output = capsys.readouterr()
        assert exc.value.code == 2 and not output.out
        assert "responses" in output.err


@pytest.mark.parametrize("option", ["--run-status", "--plan-sha256", "--responses-sha256"])
def test_cli_rejects_conflicting_values_in_either_order(command, option, capsys):
    args, paths = command
    if option == "--responses-sha256":
        args.extend([option, hashlib.sha256(paths[1].read_bytes()).hexdigest()])
    other = "failed-execution" if option == "--run-status" else "0" * 64
    for conflict in ([option, other, *args], [*args, f"{option}={other}"]):
        with pytest.raises(SystemExit) as exc:
            main(conflict)
        output = capsys.readouterr()
        assert exc.value.code == 2 and not output.out
        assert option in output.err and "conflict" in output.err.lower()

    assert main([*args, option, args[args.index(option) + 1]]) == 0
