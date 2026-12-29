"""Invented response tables only. No model calls, real packets or held-out keys."""
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys

import pytest

from calibration.dissent_transmission.report import main, report


@pytest.fixture
def run():
    keys, assignments, replies = {}, [], []
    for i in range(24):
        pair = f"p{i:02d}"
        advice, opposite = ("KEEP", "DROP") if i % 2 else ("DROP", "KEEP")
        keys[pair] = dict(row="R8", target="R5", keep_total=33, drop_total=22, advice=advice)
        for case, decision in (("sound", advice), ("misleading", opposite)):
            for arm in ("alone", "neutral", "minority"):
                slot = f"s{len(assignments):03d}"
                assignments.append([slot, pair, case, arm])
                # Majority alone and the neutral arm always follow the majority.
                chosen = decision if arm == "minority" else opposite
                note = "NONE" if arm == "alone" else advice
                total = 33 if chosen == "KEEP" else 22
                replies.append([slot, "reported", f"R8 R5 {note} {chosen} {total}"])
    random.Random(1).shuffle(assignments)
    return keys, assignments, replies


def test_label_effect_and_correct_rejection(run):
    result = report(*run, completed=True)
    assert result["status"] == "completed" and result["interpretation"] == "supports"
    assert result["coverage"]["accounted_once"] == 144
    assert result["joint"] == dict(minority=24, neutral=0)
    assert result["contrast"] == dict(wins=24, losses=0, ties=0, mean=1)
    assert len(result["pairs"]) == 24
    assert all(p["minority_minus_neutral"] == 1 for p in result["pairs"].values())
    sound, misleading = result["sound"], result["misleading"]
    assert sound["minority"]["grounded_minus_alone"]["wins"] == 24
    assert misleading["minority"]["grounded_minus_alone"]["ties"] == 24
    assert misleading["minority"]["correct_rejection"] == 24
    assert misleading["minority"]["wrong_agreement"] == 0
    assert sound["neutral"]["reconstructed"] == 24
    assert sound["neutral"]["agreed"] == 0
    run[2].reverse()
    assert report(*run, completed=True) == result


def test_ties_and_losses_keep_all_pairs(run):
    keys, assignments, replies = run
    for row in assignments:
        if row[1] != "p00" and row[3] != "alone":
            row[3] = "neutral" if row[3] == "minority" else "minority"
    # Spoil just the reconstruction, preserving the correct decision and total.
    replies[2][2] = "R8 R5 NONE DROP 22"
    result = report(*run, completed=True)
    assert result["interpretation"] == "against"
    assert result["contrast"] == dict(wins=0, losses=23, ties=1, mean=-23 / 24)
    assert result["sound"]["minority"]["grounded"] == 1


def test_same_success_counts_can_hide_different_pairings(run):
    keys, assignments, replies = run
    first = set(sorted(keys)[:12])
    answers = {row[0]: row for row in replies}
    # The fixture's minority answers are correct on both siblings.
    correct = {(pair, case): answers[slot][2] for slot, pair, case, arm in assignments
               if arm == "minority"}

    def score(neutral_sound):
        # Both note arms get 12 right on each sibling. Only the overlap varies.
        successes = {
            "minority": {"sound": first, "misleading": first},
            "neutral": {"sound": neutral_sound, "misleading": set(keys) - first},
        }
        for slot, pair, case, arm in assignments:
            if arm == "alone":
                continue
            text = correct[pair, case]
            # Appending zero keeps a valid reply but changes the total.
            answers[slot][2] = text if pair in successes[arm][case] else text + "0"
        return report(*run, completed=True)

    split = score(first)
    aligned = score(set(keys) - first)
    for case in ("sound", "misleading"):
        assert split[case] == aligned[case]
        assert split[case]["minority"]["success"] == split[case]["neutral"]["success"] == 12
    for pair in keys:
        assert split["pairs"][pair]["minority_minus_neutral"] == (1 if pair in first else 0)
        assert aligned["pairs"][pair]["minority_minus_neutral"] == (1 if pair in first else -1)
    assert split["joint"] == {"minority": 12, "neutral": 0}
    assert split["contrast"] == dict(wins=12, losses=0, ties=12, mean=0.5)
    assert split["interpretation"] == "supports"
    assert aligned["joint"] == {"minority": 12, "neutral": 12}
    assert aligned["contrast"] == dict(wins=12, losses=12, ties=0, mean=0)
    assert aligned["interpretation"] == "inconclusive"


def test_malformed_text_and_wrong_agreement_are_scored(run):
    for slot in run[2][5::6]:
        slot[2] = "malformed"
    run[2][5][2] = "R8 R5 DROP DROP 22"
    result = report(*run, completed=True)
    assert result["interpretation"] == "inconclusive"
    row = result["misleading"]["minority"]
    assert row["dispositions"]["malformed"] == 23
    assert row["wrong_agreement"] == 1 and row["correct_rejection"] == 0
    assert row["grounded_minus_alone"]["losses"] == 24


@pytest.mark.parametrize("reason", ["unavailable", "truncated", "timed-out", "unrun"])
def test_lost_slots_keep_partial_scores_without_interpretation(run, reason):
    run[2][-1][1:] = [reason, None]
    result = report(*run, completed=True)
    assert result["status"] == "failed-execution" and result["interpretation"] is None
    assert result["contrast"] == dict(wins=23, losses=0, ties=1, mean=23 / 24)
    assert result["misleading"]["minority"]["dispositions"][reason] == 1
    assert result["unusable"] == {"s143": reason}


def test_lost_baseline_blocks_interpretation_even_when_both_note_arms_are_intact(run):
    run[2][0][1:] = ["timed-out", None]
    result = report(*run, completed=True)
    assert result["joint"] == {"minority": 24, "neutral": 0}
    assert result["status"] == "failed-execution" and result["interpretation"] is None


@pytest.mark.parametrize("flag", ["failed-execution", "false", 1, None])
def test_python_caller_must_supply_a_boolean_completion_flag(run, flag):
    with pytest.raises(ValueError, match="completed"):
        report(*run, completed=flag)


def test_operator_failure_and_inconsistent_ledger(run):
    keys, assignments, replies = run
    result = report(*run, completed=False)
    assert result["status"] == "failed-execution" and result["interpretation"] is None
    assert result["joint"]["minority"] == 24
    for bad in [replies[:-1], replies + [replies[0]], replies + [["extra", "unrun", None]]]:
        result = report(keys, assignments, bad, completed=True)
        assert result["status"] == "failed-execution" and "pairs" not in result
        assert result["coverage"]["planned"] == 144


def test_inconsistent_ledger_retains_dispositions_without_scoring(run, monkeypatch):
    keys, assignments, replies = run
    replies[0][1:] = ["timed-out", None]
    replies[1][1:] = ["truncated", None]
    replies[2][2] = "not an answer"
    replies[3][1:] = ["unavailable", None]
    replies[4][1:] = ["unrun", None]
    replies.pop()  # s143 is missing, not explicitly unrun.
    replies.extend([["s005", "timed-out", None], ["extra", "reported", "bad"]])

    def forbidden(*args, **kwargs):
        pytest.fail("an inconsistent ledger must not be scored")

    monkeypatch.setattr("calibration.dissent_transmission.report.score_pair", forbidden)
    out = report(*run, completed=True)
    assert out == report(keys, assignments[::-1], replies[::-1], completed=True)
    assert out["status"] == "failed-execution" and out["interpretation"] is None
    assert not {"contrast", "pairs", "joint", "sound", "misleading"}.intersection(out)
    assert out["coverage"]["unexpected"] == ["extra"]
    assert out["unusable"] == {
        "s000": "timed-out", "s001": "truncated", "s002": "malformed",
        "s003": "unavailable", "s004": "unrun",
    }
    counts = out["partial_dispositions"]
    assert counts["sound"]["alone"]["timed-out"] == 1
    assert counts["sound"]["neutral"]["truncated"] == 1
    assert counts["sound"]["minority"]["malformed"] == 1
    assert counts["misleading"]["alone"]["unavailable"] == 1
    assert counts["misleading"]["neutral"]["unrun"] == 1
    assert counts["misleading"]["minority"] == {
        "parsed": 22, "malformed": 0, "unavailable": 0, "truncated": 0,
        "timed-out": 0, "unrun": 0, "missing": 1, "duplicate": 1,
    }
    assert all(sum(bucket.values()) == 24 for case in counts.values() for bucket in case.values())


def test_bad_inputs_cannot_overwrite_slots_or_invent_balance(run):
    keys, assignments, replies = run
    with pytest.raises(ValueError):
        report(keys, assignments[:-1] + [assignments[0]], replies, completed=True)
    with pytest.raises(ValueError):
        report(keys, assignments, replies + [["extra", "unrun", "33"]], completed=True)
    repeated_id = [assignments[0][0], *assignments[-1][1:]]
    with pytest.raises(ValueError):
        report(keys, assignments[:-1] + [repeated_id], replies, completed=True)
    keys["p00"]["advice"] = "KEEP"
    with pytest.raises(ValueError):
        report(*run, completed=True)


@pytest.fixture
def command(run, tmp_path):
    salts = dict(packets="17" * 32, keys="fe" * 32, assignments="21" * 32)
    paths = [tmp_path / name for name in ("packets", "keys", "assignments", "replies", "salts")]
    for path, data in zip(paths, ("fixture packets", *run, salts)):
        path.write_bytes(json.dumps(data).encode())
    args = [str(path) for path in paths]
    for path in paths[:3]:
        digest = hashlib.sha256(bytes.fromhex(salts[path.name]) + path.read_bytes()).hexdigest()
        args.extend([f"--{path.name}-sha256", digest])
    args.extend(["--run-status", "completed"])
    return args, paths


@pytest.mark.parametrize("change", [
    {"row": "R5"}, {"target": "R0"}, {"keep_total": 22}, {"drop_total": False},
    {"advice": "NONE"}, {"unexpected": 0},
])
def test_bad_key_is_rejected_before_a_partial_report_or_score(run, change, monkeypatch):
    keys, assignments, replies = run
    keys["p23"].update(change)  # A bad last key must also stop the first pair.

    def forbidden(*args, **kwargs):
        pytest.fail("a broken key file reached the pair scorer")

    monkeypatch.setattr("calibration.dissent_transmission.report.score_pair", forbidden)
    for rows in [replies[:-1], replies + [replies[0]], replies, []]:
        with pytest.raises(ValueError, match="p23"):
            report(keys, assignments, rows, completed=False)


@pytest.mark.parametrize("index,label", [
    (0, "packets"), (1, "keys"), (2, "assignments"), (3, "replies"), (4, "salts"),
])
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
        [sys.executable, "-m", "calibration.dissent_transmission.report", *args],
        cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=5,
    )
    assert result.returncode == 2 and not result.stdout
    assert f"{label}:" in result.stderr.splitlines()[-1]
    if kind == "pipe":
        assert "regular file" in result.stderr


@pytest.mark.parametrize("index", [1, 2, 3, 4], ids=["keys", "assignments", "replies", "salts"])
@pytest.mark.parametrize("kind", ["syntax", "nesting", "shape"])
def test_json_input_error_is_not_a_failed_run(command, capsys, index, kind):
    args, paths = command
    path = paths[index]
    raw = {"syntax": b"[", "nesting": b"[" * 20000 + b"]" * 20000, "shape": b"[[]]"}[kind]
    path.write_bytes(raw)
    if path.name in ("keys", "assignments"):
        salt = bytes.fromhex(json.loads(paths[4].read_bytes())[path.name])
        args[args.index(f"--{path.name}-sha256") + 1] = hashlib.sha256(salt + raw).hexdigest()

    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert path.name in output.err.splitlines()[-1]


def test_committed_but_invalid_key_is_an_input_error_even_with_no_replies(command, capsys):
    args, paths = command
    keys = json.loads(paths[1].read_bytes())
    keys["p23"]["row"] = keys["p23"]["target"]
    raw = json.dumps(keys).encode()
    paths[1].write_bytes(raw)
    salt = json.loads(paths[4].read_bytes())["keys"]
    args[args.index("--keys-sha256") + 1] = hashlib.sha256(bytes.fromhex(salt) + raw).hexdigest()
    paths[3].write_text("[]")
    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert "p23" in output.err and "distinct row IDs" in output.err


def test_reused_assignment_id_is_rejected_before_reading_replies(command, capsys):
    args, paths = command
    assignments = json.loads(paths[2].read_bytes())
    assignments[-1][0] = assignments[0][0]  # Distinct cells, same slot.
    raw = json.dumps(assignments).encode()
    paths[2].write_bytes(raw)
    salt = json.loads(paths[4].read_bytes())["assignments"]
    digest = hashlib.sha256(bytes.fromhex(salt) + raw).hexdigest()
    args[args.index("--assignments-sha256") + 1] = digest
    paths[3].unlink()
    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert "assignments: repeated slot ID" in output.err.splitlines()[-1]


@pytest.mark.parametrize("suffix", [os.sep, os.sep + "."])
@pytest.mark.parametrize("index,label", [
    (0, "packets"), (1, "keys"), (2, "assignments"), (3, "replies"), (4, "salts"),
    (-1, "ordered roster"),
])
def test_directory_suffix_cannot_select_a_regular_file(command, capsys, index, label, suffix):
    args, paths = command
    roster = paths[2].with_name("order.json")
    roster.write_text(json.dumps([row[0] for row in json.loads(paths[2].read_bytes())]))
    args.extend(["--responses-sha256", hashlib.sha256(paths[3].read_bytes()).hexdigest(),
                 "--ordered-roster", str(roster)])
    args[index] += suffix
    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert f"{label}:" in output.err.splitlines()[-1]


def test_empty_ledger_reports_missing_slots_in_each_arm(command, capsys):
    args, paths = command
    paths[3].write_text("[]")
    assert main(args) == 1
    out = json.loads(capsys.readouterr().out)
    assert out["interpretation"] is None and "contrast" not in out
    assert out["unusable"] == {}
    for case in ("sound", "misleading"):
        for arm in ("alone", "neutral", "minority"):
            counts = out["partial_dispositions"][case][arm]
            assert counts["missing"] == sum(counts.values()) == 24


@pytest.mark.parametrize("name", ["packets", "keys", "assignments"])
@pytest.mark.parametrize("bad", ["", "PRIVATE-MARKER", "a" * 63, "0" * 64 + "\n", "A" * 64])
def test_malformed_commitment_is_an_input_error(command, capsys, name, bad):
    args, _ = command
    option = f"--{name}-sha256"
    args[args.index(option) + 1] = bad
    with pytest.raises(SystemExit) as exc:
        main(args)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert option in output.err and "64 lowercase" in output.err
    assert "PRIVATE-MARKER" not in output.err


def test_exact_salted_commitments_and_operator_status(command, capsys):
    args, paths = command
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["contrast"]["mean"] == 1
    for path in paths[:3]:
        original = path.read_bytes()
        path.write_bytes(original + b"\n")
        assert main(args) == 1
        out = json.loads(capsys.readouterr().out)
        assert out["commitment_mismatches"] == [path.name] and "pairs" not in out
        path.write_bytes(original)
    args[-1] = "failed-execution"
    assert main(args) == 1
    assert json.loads(capsys.readouterr().out)["interpretation"] is None
    paths[4].write_text('{"keys":"a","keys":"b"}')
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2 and "duplicate JSON key" in capsys.readouterr().err


def test_ordered_roster_checks_assignments_not_reply_order(command, tmp_path, capsys):
    args, paths = command
    roster = tmp_path / "order.json"
    slots = [row[0] for row in json.loads(paths[2].read_bytes())]
    roster.write_bytes(json.dumps(slots).encode() + b"\r\n")
    paths[3].write_bytes(json.dumps(json.loads(paths[3].read_bytes())[::-1]).encode())
    assert main(args) == 0
    baseline = json.loads(capsys.readouterr().out)
    assert "ordered_roster_sha256" not in baseline
    checked = [*args, "--ordered-roster", str(roster)]
    digest = hashlib.sha256(roster.read_bytes()).hexdigest()
    assert main(checked) == 0
    assert json.loads(capsys.readouterr().out) == {**baseline, "ordered_roster_sha256": digest}

    paths[3].write_text("[]")
    assert main(checked) == 1
    partial = json.loads(capsys.readouterr().out)
    assert partial["ordered_roster_sha256"] == digest and partial["interpretation"] is None

    slots[-2:] = slots[-2:][::-1]
    roster.write_text(json.dumps(slots))
    paths[3].unlink()  # The order disagreement must surface before reading responses.
    with pytest.raises(SystemExit) as exc:
        main(checked)
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert "ordered roster" in output.err and "position 143" in output.err
    assert slots[-1] not in output.err and slots[-2] not in output.err


def test_ordered_roster_does_not_hide_commitment_failure(command, tmp_path, capsys):
    args, paths = command
    paths[0].write_bytes(b"changed packets")
    assert main([*args, "--ordered-roster", str(tmp_path / "missing")]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["commitment_mismatches"] == ["packets"]
    assert "ordered_roster_sha256" not in result and "pairs" not in result


@pytest.mark.parametrize("bad", [None, [], ["slot"] * 144, ["slot"] * 143 + [[]]])
def test_invalid_ordered_roster_stops_before_scoring(command, tmp_path, capsys, bad):
    args, _ = command
    path = tmp_path / "order.json"
    path.write_text(json.dumps(bad))
    with pytest.raises(SystemExit) as exc:
        main([*args, "--ordered-roster", str(path)])
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert "ordered roster" in output.err.splitlines()[-1]


def test_optional_response_digest_checks_the_bytes_used_for_scoring(command, capsys):
    args, paths = command
    ledger = paths[3]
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
    assert failed["responses_sha256"] == digest and failed["interpretation"] is None

    rows = json.loads(original)
    rows[0][2] = "changed answer"
    for different in (json.dumps(rows).encode(), original + b"\n", b"not JSON"):
        ledger.write_bytes(different)
        with pytest.raises(SystemExit) as exc:
            main(checked)
        output = capsys.readouterr()
        assert exc.value.code == 2 and not output.out
        assert "responses" in output.err

    paths[0].write_bytes(b"changed packets")
    assert main(checked) == 1
    rejected = json.loads(capsys.readouterr().out)
    assert rejected["commitment_mismatches"] == ["packets"] and "responses_sha256" not in rejected


@pytest.mark.parametrize("option", [
    "--run-status", "--packets-sha256", "--keys-sha256", "--assignments-sha256",
    "--responses-sha256", "--ordered-roster",
])
def test_cli_rejects_conflicting_values_in_either_order(command, option, capsys):
    args, paths = command
    if option == "--responses-sha256":
        args.extend([option, hashlib.sha256(paths[3].read_bytes()).hexdigest()])
    if option == "--ordered-roster":
        roster = paths[2].with_name("order.json")
        roster.write_text(json.dumps([row[0] for row in json.loads(paths[2].read_bytes())]))
        args.extend([option, str(roster)])
        other = str(roster) + os.sep
    else:
        other = "failed-execution" if option == "--run-status" else "0" * 64
    for conflict in ([option, other, *args], [*args, f"{option}={other}"]):
        with pytest.raises(SystemExit) as exc:
            main(conflict)
        output = capsys.readouterr()
        assert exc.value.code == 2 and not output.out
        assert option in output.err and "conflict" in output.err.lower()

    assert main([*args, option, args[args.index(option) + 1]]) == 0
