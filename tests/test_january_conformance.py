import json

import pytest

from research.parallax.irrecoverable.january import suite


def test_matrix_and_reference():
    inputs = {key: case for key, case, _ in suite.cases()}
    assert len(inputs) == 27
    assert {key.split("/")[0] for key in inputs} == {
        "no-authority-permanent-unknown-named", "conflicting-selections-withhold-both",
        "timeout-never-unrecoverable", "later-read-upgrades-exactly-one",
    }
    assert sum(len(x["steps"]) for x in inputs.values()) == 54
    assert all("expect" not in step for x in inputs.values() for step in x["steps"])
    actual = {key: suite.reference(case) for key, case in inputs.items()}
    assert suite.compare(actual) == {"matches": sorted(inputs), "disagreements": {}}


def test_disagreements_survive_beside_matches():
    actual = suite.expected()
    closed = "no-authority-permanent-unknown-named/local-archive/3-8"
    conflict = "conflicting-selections-withhold-both/two-against-one/3-8"
    timeout = "timeout-never-unrecoverable/silence/3-8"
    later = "later-read-upgrades-exactly-one/A-then-replay/3-8"
    actual[closed]["receipts"][0].pop("required_source")
    actual[conflict]["receipts"][0]["scope"]["A"] = "latest application"
    actual[timeout]["receipts"][-1]["reason"] = suite.REASONS["closed"]
    actual[later]["receipts"][0] = actual[later]["receipts"][1]
    report = suite.compare(actual)
    assert len(report["matches"]) == 23
    assert set(report["disagreements"]) == {closed, conflict, timeout, later}
    assert report["disagreements"][later]["actual"] == actual[later]


def test_missing_extra_and_changed_outcomes():
    actual = suite.expected()
    missing, changed = list(actual)[:2]
    actual["extra"] = actual.pop(missing)
    actual[changed]["outcomes"]["B"]["searches"] = 3.0
    report = suite.compare(actual)
    assert set(report["disagreements"]) == {"extra", missing, changed}
    assert len(suite.compare({})["disagreements"]) == 27


@pytest.mark.parametrize("content,code", [('{"id": {}, "id": {}}', 2), ("[]", 2), ("{}", 1)])
def test_cli_refuses_ambiguous_or_incomplete_results(tmp_path, monkeypatch, capsys, content, code):
    path = tmp_path / "candidate.json"
    path.write_text(content)
    monkeypatch.setattr("sys.argv", ["suite", "--compare", str(path)])
    if code == 2:
        with pytest.raises(SystemExit) as exc:
            suite.main()
        assert exc.value.code == 2
    else:
        assert suite.main() == code
        assert len(json.loads(capsys.readouterr().out)["disagreements"]) == 27
