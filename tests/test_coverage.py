import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest


TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from check_coverage import coverage  # noqa: E402


def test_complete_including_unrun_and_withheld():
    roster = ["a", "b", "c", "d"]
    ledger = [["d", "withheld"], ["b", "failed"], ["a", "reported"], ["c", "unrun"]]
    report = coverage(roster, ledger)
    assert report["planned"] == report["accounted_once"] == 4
    assert report["status_counts"] == {"reported": 1, "failed": 1, "unrun": 1, "withheld": 1}
    assert report["duplicates"] == {}
    assert report["missing"] == report["unexpected"] == []


def test_equal_row_count_can_hide_omissions():
    report = coverage(["a", "b", "c"], [["b", "reported"], ["b", "failed"], ["z", "unrun"]])
    assert report["missing"] == ["a", "c"]
    assert report["unexpected"] == ["z"]
    assert report["duplicates"] == {"b": 2}
    assert report["accounted_once"] == sum(report["status_counts"].values()) == 0


@pytest.mark.parametrize("roster,ledger", [
    ([], []), (["a", "a"], []), ([" a"], []), (["a"], {}),
    (["a"], [["a", "unknown"]]), (["a"], [["a"]]),
])
def test_malformed_inputs(roster, ledger):
    with pytest.raises(ValueError):
        coverage(roster, ledger)


@pytest.mark.parametrize("bad", ["slot-\ud83e", "slot-\uddea", "slot-\ud83e\uddea"])
def test_surrogate_code_units_cannot_identify_a_slot(bad):
    with pytest.raises(ValueError, match="roster entry 2"):
        coverage(["first", bad], [])
    with pytest.raises(ValueError, match="ledger row 2"):
        coverage(["first"], [["first", "reported"], [bad, "failed"]])


def test_cli_distinguishes_json_escapes_from_malformed_slot_ids(tmp_path):
    roster, ledger = tmp_path / "roster.json", tmp_path / "ledger.json"

    def run(planned, rows):
        roster.write_bytes(planned)
        ledger.write_bytes(json.dumps(rows, ensure_ascii=False).encode("utf-8", "surrogatepass"))
        return subprocess.run(
            [sys.executable, str(TOOLS / "check_coverage.py"), str(roster), str(ledger),
             "--roster-sha256", hashlib.sha256(planned).hexdigest()],
            capture_output=True, text=True,
        )

    # A JSON escape pair in the roster matches a literal UTF-8 character.
    slot = "slot-\U0001f9ea"
    planned = br'["slot-\ud83e\uddea"]'
    rows = [[slot, "reported"]]
    valid = run(planned, rows)
    assert valid.returncode == 0
    assert json.loads(valid.stdout)["accounted_once"] == 1

    # Two separately encoded halves can otherwise count as another slot
    # even though both IDs serialize to the same key in the report.
    broken = "slot-\ud83e\uddea"
    both = json.dumps([slot, broken], ensure_ascii=False).encode("utf-8", "surrogatepass")
    rows.append([broken, "failed"])
    for raw in (both, planned):
        result = run(raw, rows)
        assert result.returncode == 2 and not result.stdout
        assert "Traceback" not in result.stderr


def test_cli_distinguishes_missing_row_from_changed_roster(tmp_path):
    roster, ledger = tmp_path / "roster.json", tmp_path / "ledger.json"
    roster.write_bytes(b'["x"]\n')
    digest = hashlib.sha256(roster.read_bytes()).hexdigest()
    command = [sys.executable, str(TOOLS / "check_coverage.py"), str(roster), str(ledger),
               "--roster-sha256", digest]
    ledger.write_text("[]")
    missing = subprocess.run(command, capture_output=True, text=True)
    assert missing.returncode == 1
    assert json.loads(missing.stdout)["missing"] == ["x"]
    ledger.write_text('[["x","failed"]]')
    assert subprocess.run(command, capture_output=True).returncode == 0
    roster.write_bytes(b'[]\n')
    changed = subprocess.run(command, capture_output=True, text=True)
    assert changed.returncode == 2
    assert "commitment" in changed.stderr


def test_cli_cannot_replace_a_committed_roster_with_a_shorter_one(tmp_path):
    roster, ledger = tmp_path / "roster.json", tmp_path / "ledger.json"
    published = hashlib.sha256(b'["x","y"]\n').hexdigest()
    roster.write_bytes(b'["x"]\n')
    shorter = hashlib.sha256(roster.read_bytes()).hexdigest()
    ledger.write_bytes(b'[["x","reported"]]\n')
    command = [sys.executable, str(TOOLS / "check_coverage.py"), str(roster), str(ledger)]

    def check(first, second):
        return subprocess.run(
            [*command, "--roster-sha256", first, f"--roster-sha256={second}"],
            capture_output=True, text=True,
        )

    for first, second in [(published, shorter), (shorter, published)]:
        result = check(first, second)
        assert result.returncode == 2 and not result.stdout
        assert "--roster-sha256" in result.stderr and "conflict" in result.stderr.lower()

    repeated = check(shorter, shorter)
    assert repeated.returncode == 0
    assert json.loads(repeated.stdout)["accounted_once"] == 1


@pytest.fixture
def compare_ledgers(tmp_path):
    def run(roster, first, second, *options):
        paths = [tmp_path / name for name in ("roster", "first", "second")]
        for path, data in zip(paths, (roster, first, second)):
            path.write_bytes(json.dumps(data).encode())
        digest = hashlib.sha256(paths[0].read_bytes()).hexdigest()
        return subprocess.run(
            [sys.executable, str(TOOLS / "check_coverage.py"), *paths[:2],
             "--roster-sha256", digest, "--compare-with", paths[2], *options],
            capture_output=True, text=True,
        )

    return run


@pytest.mark.parametrize("index,label", [(0, "roster"), (1, "first ledger"), (2, "second ledger")])
@pytest.mark.parametrize("nested", [False, True], ids=["syntax", "nesting"])
def test_unreadable_json_identifies_the_input_and_never_signals_gaps(tmp_path, index, label, nested):
    paths = [tmp_path / name for name in ("roster", "first", "second")]
    data = [b'["a"]', b'[]', b'[]']
    data[index] = b"[" * 20000 + b"]" * 20000 if nested else b"["
    for path, raw in zip(paths, data):
        path.write_bytes(raw)

    run = subprocess.run(
        [sys.executable, str(TOOLS / "check_coverage.py"), *paths[:2],
         "--roster-sha256", hashlib.sha256(data[0]).hexdigest(), "--compare-with", paths[2]],
        capture_output=True, text=True,
    )
    assert run.returncode == 2 and not run.stdout
    assert label in run.stderr and "Traceback" not in run.stderr


@pytest.mark.parametrize("index,label", [(0, "roster"), (1, "first ledger"), (2, "second ledger")])
@pytest.mark.parametrize("kind", [
    "missing",
    pytest.param("pipe", marks=pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="no named pipes")),
])
def test_unreadable_file_names_its_role_without_waiting(tmp_path, index, label, kind):
    paths = [tmp_path / name for name in ("a.json", "b.json", "c.json")]
    data = [b'["a"]', b'[]', b'[]']
    for i, path in enumerate(paths):
        if i != index:
            path.write_bytes(data[i])
    if kind == "pipe":
        os.mkfifo(paths[index])  # No writer.

    run = subprocess.run(
        [sys.executable, str(TOOLS / "check_coverage.py"), *paths[:2],
         "--roster-sha256", hashlib.sha256(data[0]).hexdigest(), "--compare-with", paths[2]],
        capture_output=True, text=True, timeout=5,
    )
    assert run.returncode == 2 and not run.stdout
    assert label in run.stderr and paths[index].name in run.stderr
    if kind == "pipe":
        assert "regular file" in run.stderr


@pytest.mark.parametrize("index,label", [(0, "roster"), (1, "first ledger"), (2, "second ledger")])
def test_coverage_does_not_strip_a_directory_suffix_from_a_file(tmp_path, index, label):
    paths = [tmp_path / name for name in ("roster", "first", "second")]
    for path, raw in zip(paths, (b'["a"]', b'[["a","reported"]]', b'[["a","failed"]]')):
        path.write_bytes(raw)
    digest = hashlib.sha256(paths[0].read_bytes()).hexdigest()
    for suffix in (os.sep, os.sep + "."):
        args = list(map(str, paths))
        args[index] += suffix
        run = subprocess.run(
            [sys.executable, TOOLS / "check_coverage.py", *args[:2],
             "--roster-sha256", digest, "--compare-with", args[2]],
            capture_output=True, text=True, timeout=5,
        )
        assert run.returncode == 2 and not run.stdout
        assert label in run.stderr and "Traceback" not in run.stderr


def test_repeated_comparison_uses_the_supplied_spelling(compare_ledgers, tmp_path):
    rows = [["a", "reported"]]
    second = str(tmp_path / "second")
    repeated = compare_ledgers(["a"], rows, rows, "--compare-with", second)
    assert repeated.returncode == 0
    for other in (second + os.sep, os.path.join(tmp_path, ".", "second")):
        conflict = compare_ledgers(["a"], rows, rows, "--compare-with", other)
        assert conflict.returncode == 2 and not conflict.stdout
        assert "conflicting --compare-with" in conflict.stderr


def test_invalid_shared_roster_is_not_attributed_to_either_ledger(compare_ledgers):
    run = compare_ledgers(["a", "a"], [], [])
    assert run.returncode == 2 and not run.stdout
    assert "roster" in run.stderr and "ledger" not in run.stderr


def test_equal_totals_can_hide_zero_overlap(compare_ledgers):
    roster = ["a", "b"]
    first = [["a", "reported"], ["b", "failed"]]
    aligned = compare_ledgers(roster, first, first[::-1])
    disjoint = compare_ledgers(roster, first, [["b", "reported"], ["a", "failed"]])
    assert aligned.returncode == disjoint.returncode == 0
    same, different = json.loads(aligned.stdout), json.loads(disjoint.stdout)
    assert same["first"] == same["second"] == different["first"] == different["second"]
    assert same["status_pairs"]["reported"]["reported"] == 1
    assert different["status_pairs"]["reported"]["reported"] == 0
    assert different["status_pairs"]["reported"]["failed"] == 1
    assert different["status_pairs"]["failed"]["reported"] == 1


def test_pairing_keeps_each_planned_id_once_even_with_gaps(compare_ledgers):
    roster = ["a", "b", "c", "d", "e"]
    first = [["a", "reported"], ["b", "withheld"], ["c", "failed"], ["c", "reported"]]
    second = [["other", "reported"], ["b", "unrun"], ["c", "reported"], ["d", "failed"]]
    run = compare_ledgers(roster, first, second)
    assert run.returncode == 1
    report = json.loads(run.stdout)
    assert report["first"] == coverage(roster, first)
    assert report["second"] == coverage(roster, second)
    pairs = report["status_pairs"]
    assert sum(sum(row.values()) for row in pairs.values()) == len(roster)
    assert pairs["reported"]["missing"] == pairs["withheld"]["unrun"] == 1
    assert pairs["duplicate"]["reported"] == 1
    assert pairs["missing"]["failed"] == pairs["missing"]["missing"] == 1
    assert pairs["reported"]["reported"] == 0


def test_comparison_checks_both_ledgers_and_rejects_conflicting_paths(compare_ledgers):
    only = [["a", "reported"]]
    unexpected = only + [["extra", "unrun"]]
    for left, right in [(only, unexpected), (unexpected, only)]:
        run = compare_ledgers(["a"], left, right)
        assert run.returncode == 1
        assert json.loads(run.stdout)["status_pairs"]["reported"]["reported"] == 1
    invalid = compare_ledgers(["a"], only, [["a", "missing"]])
    assert invalid.returncode == 2 and not invalid.stdout
    assert "unknown status" in invalid.stderr
    conflict = compare_ledgers(["a"], only, only, "--compare-with", "different")
    assert conflict.returncode == 2 and not conflict.stdout
    assert "conflicting --compare-with" in conflict.stderr


def test_digest_checks_the_bytes_even_when_coverage_is_incomplete(tmp_path):
    roster, ledger = tmp_path / "roster", tmp_path / "ledger"
    roster.write_bytes(b'["a","b"]')
    ledger.write_bytes(b'[["a","failed"]]\n')
    digest = hashlib.sha256(ledger.read_bytes()).hexdigest()
    command = [sys.executable, str(TOOLS / "check_coverage.py"), roster, ledger,
               "--roster-sha256", hashlib.sha256(roster.read_bytes()).hexdigest()]

    def run(*options):
        return subprocess.run([*command, *options], capture_output=True, text=True)

    original = run()
    checked = run("--ledger-sha256", digest, "--ledger-sha256", digest)
    assert original.returncode == checked.returncode == 1
    assert json.loads(checked.stdout) == {**json.loads(original.stdout), "ledger_sha256": digest}
    ledger.write_bytes(ledger.read_bytes().rstrip())
    assert run().stdout == original.stdout
    changed = run("--ledger-sha256", digest)
    assert changed.returncode == 2 and not changed.stdout
    assert "SHA-256" in changed.stderr

    orphan = run("--second-ledger-sha256", digest)
    assert orphan.returncode == 2 and not orphan.stdout
    assert "--compare-with" in orphan.stderr


def test_ledger_digests_distinguish_pairs_with_identical_counts(compare_ledgers):
    roster = ["a", "b"]
    first = [["a", "reported"], ["b", "reported"]]
    second = [["a", "reported"], ["b", "failed"]]
    changed = [["a", "failed"], ["b", "reported"]]
    left, right = [hashlib.sha256(json.dumps(rows).encode()).hexdigest()
                   for rows in (first, second)]
    original = compare_ledgers(roster, first, second)
    assert original.stdout == compare_ledgers(roster, first, changed).stdout

    options = ("--ledger-sha256", left, "--second-ledger-sha256", right)
    checked = compare_ledgers(roster, first, second, *options)
    assert checked.returncode == 0, checked.stderr
    report = json.loads(checked.stdout)
    assert report["first"].pop("ledger_sha256") == left
    assert report["second"].pop("ledger_sha256") == right
    assert report == json.loads(original.stdout)

    for a, b, side in [(first, changed, "second"), (changed, second, "first")]:
        mismatch = compare_ledgers(roster, a, b, *options)
        assert mismatch.returncode == 2 and not mismatch.stdout
        assert side in mismatch.stderr and "SHA-256" in mismatch.stderr


@pytest.mark.parametrize("flag,side", [
    ("--ledger-sha256", "first"), ("--second-ledger-sha256", "second"),
])
def test_each_ledger_digest_is_optional_but_cannot_be_overridden(compare_ledgers, flag, side):
    rows = [["a", "failed"]]
    digest = hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    checked = compare_ledgers(["a"], rows, rows, flag, digest, flag, digest)
    assert checked.returncode == 0, checked.stderr
    report = json.loads(checked.stdout)
    assert report[side]["ledger_sha256"] == digest
    assert "ledger_sha256" not in report["first" if side == "second" else "second"]
    for a, b in [(digest, "0" * 64), ("0" * 64, digest)]:
        conflict = compare_ledgers(["a"], rows, rows, flag, a, flag, b)
        assert conflict.returncode == 2 and not conflict.stdout
        assert "conflict" in conflict.stderr and flag in conflict.stderr


@pytest.mark.parametrize("paired", [False, True])
def test_include_roster_sha256_identifies_exact_input_even_with_gaps(tmp_path, paired):
    roster, ledger = tmp_path / "roster", tmp_path / "ledger"
    ledger.write_bytes(b'[["a","reported"]]')
    command = [sys.executable, TOOLS / "check_coverage.py", roster, ledger]
    if paired:
        other = tmp_path / "second"
        other.write_bytes(b'[["a","failed"]]')
        command.extend(["--compare-with", other])

    def run(digest, *options):
        return subprocess.run([*command, "--roster-sha256", digest, *options],
                              capture_output=True, text=True)

    flag = "--include-roster-sha256"
    for raw, code in [(b'["a"]', 0), (b'["a","b"]', 1)]:
        roster.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        original = run(digest)
        assert original.returncode == code
        assert "roster_sha256" not in json.loads(original.stdout)

        # A final newline changes the commitment without changing any slot.
        for data in (raw, raw + b"\n"):
            roster.write_bytes(data)
            expected = hashlib.sha256(data).hexdigest()
            checked = run(expected, flag)
            assert checked.returncode == code, checked.stderr
            assert json.loads(checked.stdout) == {
                **json.loads(original.stdout), "roster_sha256": expected,
            }

        mismatch = run(digest, flag)
        assert mismatch.returncode == 2 and not mismatch.stdout
        assert "commitment" in mismatch.stderr
