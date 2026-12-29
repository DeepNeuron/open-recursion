"""Offline controls for the Inspect adapter. Only the round trips need Inspect."""

import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as Obj

import pytest

from integrations.inspect_ai.audit import audit, main, read_log, unique_fields

SHIPPING = Path(__file__).resolve().parents[1] / "integrations/inspect_ai/shipping.json"


@pytest.fixture
def pair():
    review = json.loads(SHIPPING.read_text())

    def run(name, answers):
        samples = []
        for case, answer, label in zip(
            review["cases"], answers, ["charge", "charge", "free"], strict=True
        ):
            samples.append(
                Obj(
                    id=case["id"],
                    epoch=1,
                    input=case["input"],
                    target=label,
                    scores={"match": Obj(value="C" if answer == label else "I")},
                    output=Obj(completion=answer),
                    error=None,
                    invalidation=None,
                    limit=None,
                )
            )
        return Obj(
            eval=Obj(task="shipping", task_id=name, task_version=1),
            samples=samples,
            status="success",
            invalidated=False,
            total_samples=3,
        )

    return (
        run("old", ["charge", "free", "free"]),
        run("new", ["charge", "charge", "free"]),
        review,
    )


def test_frozen_answers_reverse_ranking_only_on_bad_key(pair):
    a, b, review = pair
    b.samples.reverse()
    saved = deepcopy(pair)
    report = audit(*pair)
    assert saved == pair
    assert report["cases"][1]["changed_scores"] == ["baseline", "candidate"]
    assert report["independence"] == "unverified"
    assert [r["id"] for r in report["cases"] if r["reference_disagrees"]] == ["B"]
    assert report["comparison"] == {
        "logged": {"correct": {"baseline": 2, "candidate": 3}, "winner": "candidate"},
        "reference": {"correct": {"baseline": 3, "candidate": 2}, "winner": "baseline"},
        "winner_changed": True,
    }
    for log, score in ((a, "C"), (b, "I")):
        log.samples[1].target = "free"
        log.samples[1].scores["match"].value = score
    corrected = audit(*pair)
    assert not any(row["reference_disagrees"] for row in corrected["cases"])
    assert corrected["comparison"]["logged"] == report["comparison"]["reference"]
    assert not corrected["comparison"]["winner_changed"]


@pytest.mark.parametrize(
    "field, value, reason",
    [
        ("error", True, "error"),
        ("limit", True, "limited"),
        ("invalidation", True, "invalidated"),
        ("scores", None, "unscored"),
        ("scores", {"other": Obj(value="C")}, "unscored"),
        ("scores", {"match": Obj(value=0.5)}, "unsupported"),
        ("scores", {"match": Obj(value="I")}, "score_mismatch"),
        ("output", Obj(completion=""), "no_answer"),
    ],
)
def test_never_promote_incomplete_or_incompatible_pairs(pair, field, value, reason):
    setattr(pair[1].samples[1], field, value)
    result = audit(*pair)
    assert result["runs"]["candidate"]["coverage"] == {"scored": 2, reason: 1}
    assert result["comparison"] is None and result["blockers"]


def test_missing_from_both_runs_is_visible(pair):
    for log in pair[:2]:
        log.samples.pop(1)
        log.total_samples = None
    report = audit(*pair)
    assert report["planned_per_run"] == 3
    assert report["cases"][1]["status"] == {"baseline": "missing", "candidate": "missing"}
    assert report["comparison"] is None


def test_distinct_epochs_and_typed_ids(pair):
    for log in pair[:2]:
        log.samples[0].id, log.samples[2].id = 1, "1"
        log.samples.append(deepcopy(log.samples[0]))
        log.samples[-1].epoch = 2
        log.total_samples = 4
    cases = pair[2]["cases"]
    cases[0]["id"], cases[2]["id"] = 1, "1"
    cases.append(dict(cases[0], epoch=2))
    report = audit(*pair)
    assert report["comparison"]["reference"]["correct"] == {"baseline": 4, "candidate": 3}


def test_no_common_target(pair):
    s = pair[1].samples[1]
    s.target = "free"
    s.scores["match"].value = "I"
    report = audit(*pair)
    assert report["cases"][1]["shared_target"] is False
    assert report["comparison"] is None


@pytest.mark.parametrize(
    "field,value", [("status", "cancelled"), ("invalidated", True), ("total_samples", 4)]
)
def test_log_blockers(pair, field, value):
    setattr(pair[0], field, value)
    assert audit(*pair)["comparison"] is None


def test_same_run_and_different_task_rejected(pair):
    a, b, review = pair
    with pytest.raises(ValueError, match="distinct"):
        audit(a, a, review)
    b.eval.task = "other"
    with pytest.raises(ValueError, match="same task"):
        audit(*pair)


def test_tie_is_not_an_advantage(pair):
    pair[1].samples = deepcopy(pair[0].samples)
    report = audit(*pair)
    assert report["comparison"]["logged"]["winner"] == "tie"
    assert report["comparison"]["reference"]["winner"] == "tie"


@pytest.mark.parametrize(
    "field,value", [("epoch", 0), ("id", True), ("id", "unknown"), ("input", "Different order")]
)
def test_bad_alignment(pair, field, value):
    setattr(pair[0].samples[1], field, value)
    with pytest.raises(ValueError):
        audit(*pair)


def test_duplicates_rejected(pair):
    with pytest.raises(ValueError, match="Duplicate"):
        json.loads('{"id":1,"id":2}', object_pairs_hook=unique_fields)
    pair[0].samples.append(pair[0].samples[0])
    with pytest.raises(ValueError, match="Duplicate"):
        audit(*pair)
    pair[2]["cases"].append(pair[2]["cases"][0])
    with pytest.raises(ValueError, match="Duplicate planned"):
        audit(*pair)


@pytest.mark.parametrize("fmt,corrected", [("eval", False), ("json", True)])
def test_inspect_round_trip(tmp_path, monkeypatch, capsys, fmt, corrected):
    pytest.importorskip("inspect_ai")
    from integrations.inspect_ai.demo import generate

    a, b = generate(tmp_path, corrected=corrected, log_format=fmt)
    before = [p.read_bytes() for p in (a, b)]
    capsys.readouterr()
    monkeypatch.setattr("sys.argv", ["audit", str(a), str(b), str(SHIPPING)])
    assert main() == 0
    report = json.loads(capsys.readouterr().out)
    assert report["comparison"]["winner_changed"] is not corrected
    assert report["comparison"]["reference"]["winner"] == "baseline"
    assert [p.read_bytes() for p in (a, b)] == before
    assert read_log(a).total_samples == 3


def test_incompatible_task_versions(pair):
    pair[1].eval.task_version = 2
    with pytest.raises(ValueError, match="same task"):
        audit(*pair)


def test_reference_change_can_leave_scores_unchanged(pair):
    pair[2]["cases"][0]["expected"] = "waived"
    pair[0].samples[0].output.completion = "decline"
    pair[1].samples[0].output.completion = "decline"
    for log in pair[:2]:
        log.samples[0].scores["match"].value = "I"
    row = audit(*pair)["cases"][0]
    assert row["reference_disagrees"] and row["changed_scores"] == []


def test_incomplete_cli_exit(pair, monkeypatch, capsys):
    pair[1].samples.pop()
    logs = iter(pair[:2])
    monkeypatch.setattr("integrations.inspect_ai.audit.read_log", lambda _: next(logs))
    monkeypatch.setattr("sys.argv", ["audit", "a.eval", "b.eval", str(SHIPPING)])
    assert main() == 1
    assert json.loads(capsys.readouterr().out)["comparison"] is None


@pytest.mark.parametrize("suffix", [".eval", ".json"])
def test_invalid_logs_do_not_dump_sample_text(tmp_path, suffix, capsys, monkeypatch):
    pytest.importorskip("inspect_ai")
    path = tmp_path / ("broken" + suffix)
    path.write_text('{"input":"private prompt"}')
    monkeypatch.setattr("sys.argv", ["audit", str(path), str(path), str(SHIPPING)])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    error = capsys.readouterr().err
    assert "Cannot read Inspect log" in error and "private prompt" not in error
