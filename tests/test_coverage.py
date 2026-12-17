import hashlib
import json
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
