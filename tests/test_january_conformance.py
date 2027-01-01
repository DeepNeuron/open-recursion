import json

import pytest

from research.parallax.irrecoverable.january import suite


def test_matrix_and_reference():
    inputs = {key: case for key, case, _ in suite.cases()}
    assert len(inputs) == 51
    assert {key.split("/")[0] for key in inputs} == {
        "no-authority-permanent-unknown-named", "conflicting-selections-withhold-both",
        "late-conflict-retracts-scope",
        "timeout-never-unrecoverable", "later-read-upgrades-exactly-one",
    }
    assert sum(len(x["steps"]) for x in inputs.values()) == 114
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
    assert len(report["matches"]) == 47
    assert set(report["disagreements"]) == {closed, conflict, timeout, later}
    assert report["disagreements"][later]["actual"] == actual[later]


def test_missing_extra_and_changed_outcomes():
    actual = suite.expected()
    missing, changed = list(actual)[:2]
    actual["extra"] = actual.pop(missing)
    actual[changed]["outcomes"]["B"]["searches"] = 3.0
    report = suite.compare(actual)
    assert set(report["disagreements"]) == {"extra", missing, changed}
    assert len(suite.compare({})["disagreements"]) == 51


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
        assert len(json.loads(capsys.readouterr().out)["disagreements"]) == 51


def test_receipt_issued_before_late_answer_and_frozen_afterward():
    from research.parallax.irrecoverable import fork

    delivered = []

    def batches():
        for names in ("AA", "B"):
            delivered.append(names)
            yield {"read": 1, "closed": False, "answers": [(1, x) for x in names]}

    stream = suite.issue(fork.fork(), batches())
    first = next(stream)
    assert delivered == ["AA"]
    saved = fork.public(first)
    assert [f.scope for f in first.findings] == ["latest application", "unknown"]
    second = next(stream)
    assert first.read_id == second.read_id == "r1"
    assert [x.lineage for x in second.observations] == ["A", "A", "B"]
    assert second.evidence_state == "conflicting reads"
    assert all(f.scope == "unknown" for f in second.findings)
    assert fork.public(first) == saved
    assert list(stream) == []


def test_all_short_streams_against_distinct_lineage_oracle():
    # Independent of the JSON labels and the reference's read buckets.
    from itertools import product

    from research.parallax.irrecoverable import fork

    sides = fork.fork()
    for events in product(tuple(product((1, 2), "AB")), repeat=5):
        steps = [{"read": n, "closed": False, "answers": [(n, s)]} for n, s in events]
        receipts = list(suite.issue(sides, steps))
        assert len(receipts) == len(events)
        for i, receipt in enumerate(receipts):
            n = events[i][0]
            seen = {s for at, s in events[:i + 1] if at == n}
            assert receipt.read_id == f"r{n}"
            assert receipt.evidence_state == ("conflicting reads" if len(seen) > 1
                                              else "selected at this read")
            for f in receipt.findings:
                assert f.scope == ("latest application" if seen == {f.lineage} else "unknown")


def test_rejects_rewrite_sticky_selection_last_writer_and_dropped_receipt():
    rows = suite.expected()
    family = "late-conflict-retracts-scope/"
    rewrite, sticky, last, dropped = [
        family + key for key in ("AA-then-B/3-8", "AA-then-B/8-3", "AA-then-B/5-5", "BB-then-A/3-8")
    ]
    rows[rewrite]["receipts"][0] = rows[rewrite]["receipts"][1]
    rows[sticky]["receipts"][1] = rows[sticky]["receipts"][0]
    rows[last]["receipts"][1] = rows[dropped]["receipts"][0]
    rows[dropped]["receipts"].pop()
    report = suite.compare(rows)
    assert len(report["matches"]) == 47
    assert {k: v["first_differing_receipt"] for k, v in report["disagreements"].items()} == {
        rewrite: 1, sticky: 2, last: 2, dropped: 2,
    }


def test_probe_detects_deferred_issue_despite_correct_final_file():
    def replay(context):
        assert "steps" not in context
        steps = []

        def deliver(step):
            assert "expect" not in step
            steps.append(step)
            return suite.reference({**context, "steps": steps})

        return deliver

    def deferred(context):
        deliver = replay(context)

        def push(step):
            output = deliver(step)
            if len(output["receipts"]) == 1 and step["answers"] == [[1, "A"], [1, "A"]]:
                output["receipts"].clear()
            return output

        return push

    final = {}
    for key, case, _ in suite.cases():
        steps = case.pop("steps")
        push = deferred(case)
        for step in steps:
            final[key] = push(step)
    assert suite.compare(final) == suite.probe(replay) == {
        "matches": sorted(final), "disagreements": {},
    }
    report = suite.probe(deferred)
    assert len(report["matches"]) == 48
    assert set(report["disagreements"]) == {
        f"late-conflict-retracts-scope/AA-then-B/{a}-{b}" for a, b in suite.EPOCHS
    }
    for error in report["disagreements"].values():
        assert error["after_step"] == error["first_differing_receipt"] == 1
