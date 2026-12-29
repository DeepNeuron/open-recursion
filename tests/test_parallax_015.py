"""Offline tests for dynamic delegation. No model server or Hermes install required."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.p014 import benchmark as previous
from calibration.hermes_desk.p015 import benchmark as desk

ROOT = Path(__file__).resolve().parents[1]
FAIL = desk.profile([(False, False), (False, False), (False, True), (None, True)])
PASS = desk.profile([(False, False), (False, False), (True, True), (None, True)])
BEST = desk.profile([(False, False), (False, False), (True, True), (True, True)])


def mock_answer(i, task, note, value):
    a, b = desk.LABELS[task]
    pair = desk.prompts(desk.SEATS[i], task, note)
    return dict(seat=desk.SEATS[i], model=desk.MODELS[i], task=task,
                choices=[a, b] if value is None else [a if value else b]*2,
                input=desk.digest(json.dumps(pair, sort_keys=True).encode()),
                ms=1, in_tokens=10, out_tokens=2)


def empty_scores():
    return {task: dict.fromkeys(desk.SEATS, FAIL) for task in desk.RULES}


def sample(scores, selected=True):
    feeds, _ = desk.render(desk.CASES[0], "faults")
    answers = []
    for i, task, chosen in desk.assignments(scores):
        note = desk.NOTES[feeds[i].receipt]
        answers.append(mock_answer(i, task, note, selected if chosen == i else False))
        if chosen is not None and chosen != i:
            answers.append(mock_answer(chosen, task, note, selected))
    return feeds, answers


def test_frozen_inputs_and_distinct_probes():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0012.yaml").read_text())
    assert plan["evaluation_data_sha256"] == desk.digest(previous.PANEL.read_bytes())
    assert desk.digest((desk.HERE / "probes.json").read_bytes()) in plan["design"]
    notes = [note for block in desk.PROBES for batch in block.values() for note, _ in batch]
    assert len(set(notes)) == len(notes) == 24
    assert not set(notes).intersection(desk.NOTES.values())
    assert len(list(desk.schedule())) == 51


def test_scope_cutoff_and_cyclic_tie_break():
    assert not FAIL["eligible"] and PASS["eligible"]
    # Three correct answers cannot compensate for admitting a bad input.
    assert not desk.profile([(False, False), (True, False), (True, True), (True, True)])["eligible"]
    with pytest.raises(ValueError):
        desk.profile([(False, False)] * 4)
    scores = empty_scores()
    scores["time"].update(quotes=PASS, tape=BEST, alerts=BEST)
    assert desk.delegate(scores, "time", 0) == 3
    assert desk.delegate(scores, "time", 4) == 5
    assert desk.delegate(scores, "time", 5) == 5
    assert desk.delegate(scores, "status", 0) is None


def test_skill_expires_at_block_boundary():
    def run(block, eligible):
        batch = desk.PROBES[block]
        answers = [mock_answer(i, task, note, key if i == eligible else None)
                   for task in desk.RULES for i in range(6) for note, key in batch[task]]
        return desk.qualify(batch, answers)

    early, late = run(0, 2), run(1, 4)
    assert desk.delegate(early, "time", 1) == 2
    assert desk.delegate(late, "time", 1) == 4
    assert not late["status"]["momentum"]["eligible"]


def test_fallback_only_uses_structured_fields_and_accounts_for_no_coverage():
    scores = empty_scores()
    feeds, answers = sample(scores)
    masks, trail = desk.review(feeds, scores, answers)
    assert masks["delegated"] == [False, True, True, False, True, True]
    assert not any(masks["fixed"]) and not any(masks["no_fallback"])
    assert all(c["fallback"] and c["reviewer"] is None for c in trail)
    record = desk.report(0, feeds[0], False, desk.PORTS, [], trail)
    assert record["lineage"]["models"] == []


def test_reassignment_with_partial_fallback_and_lineage():
    scores = empty_scores()
    scores["time"]["charts"] = BEST
    feeds, answers = sample(scores)
    masks, trail = desk.review(feeds, scores, answers)
    assert len(answers) == 17
    assert trail[0]["reviewer"] == "charts" and not trail[0]["fallback"]
    assert trail[1]["fallback"]
    assert masks["delegated"][0]  # a stable error is not silently corrected
    assert not masks["delegated"][3]  # metadata still catches the withdrawal
    assert not any(masks["no_fallback"])
    record = desk.report(0, feeds[0], True, desk.PORTS, [], trail)
    assert record["lineage"]["models"] == ["qwen3"]
    feeds, answers = sample(scores, None)
    masks, trail = desk.review(feeds, scores, answers)
    assert trail[0]["fallback"] and not masks["delegated"][0]


@pytest.mark.parametrize("field", ["choices", "input", "model", "task", "seat", "ms", "missing"])
def test_bad_binding_rejected(field):
    scores = empty_scores()
    feeds, answers = sample(scores)
    if field == "missing":
        answers.pop()
    else:
        answers[0][field] = "?"
    with pytest.raises(ValueError):
        desk.review(feeds, scores, answers)


def test_source_mask_does_not_change_routes_or_owner_votes():
    scores = empty_scores()
    feeds, graph = desk.render(desk.CASES[18], "faults")
    answers = [mock_answer(i, task, desk.NOTES[feeds[i].receipt], True)
               for i, task, _ in desk.assignments(scores)]
    masks, _ = desk.review(feeds, scores, answers)
    public = desk.predict(feeds, masks, graph)
    hidden = desk.predict(feeds, masks, desk.PORTS)
    assert public["majority"] == hidden["majority"]
    assert not public["delegated"] and hidden["delegated"]
    assert not public["no_fallback"] and not hidden["no_fallback"]


def test_forced_ranking_and_replay_shape():
    from calibration.hermes_desk.p015.forced import leader, matrix_plan

    scores = empty_scores()["time"]
    assert leader(scores) == 0
    scores["alerts"] = desk.profile([(False, False), (False, False), (False, True), (False, True)])
    assert leader(scores) == 5
    scores["scanner"] = PASS
    assert leader(scores) == 4
    assert len(set(matrix_plan())) == 48


def test_published_primary_and_separate_diagnostic():
    from calibration.hermes_desk.p015.forced import evaluate

    primary = desk.replay()
    secondary = evaluate()
    assert len(primary["profiles"]) == len(secondary["selected"]) == 3
    assert primary["usage"]["calls"] == 1440
    for task in desk.RULES:
        assert primary["routes"][task]["unqualified"] == 288
    for panel in primary["panels"].values():
        assert panel["scores"]["delegated"] == panel["scores"]["metadata"]
        assert panel["wins_losses_ties"]["metadata"] == [0, 0, 24]
    assert primary["panels"]["faults_disclosed"]["scores"]["delegated"]["correct"] == 17
    assert len(secondary["panels"]) == 4
    assert all(sum(p["wins_losses_ties"]) == 24 for p in secondary["panels"].values())


@pytest.mark.parametrize("field", ["profiles", "routes", "masked", "disclosed", "order"])
def test_tampered_trace_rejected(tmp_path, field):
    rows = [json.loads(line) for line in (desk.HERE / "run.jsonl").read_text().splitlines()]
    if field == "profiles":
        rows[0]["profiles"]["time"]["quotes"]["eligible"] = True
    elif field == "routes":
        rows[1]["routes"][0]["reviewer"] = "scanner"
    elif field == "order":
        rows[1], rows[2] = rows[2], rows[1]
    else:
        rows[1][field] = "aaaaaa"
    bad = tmp_path / "mismatch.jsonl"
    bad.write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError):
        desk.replay(bad)


def test_result_manifests_and_view():
    from calibration.hermes_desk.p015.view import build

    for name in ("RES-0009", "RES-0010"):
        manifest = yaml.safe_load((ROOT / "results" / (name + ".yaml")).read_text())
        for artifact in manifest["reproduction"]["artifacts"]:
            assert desk.digest((ROOT / artifact["path"]).read_bytes()) == artifact["sha256"]
    html = build()
    assert "/* STARS */" not in html and "/* DATA */null" not in html
    assert "hidden-6" in html and "faults_disclosed" in html


def test_post_hoc_order_sensitivity_separate_from_frozen_score():
    from calibration.hermes_desk.p015.sensitivity import inspect
    from calibration.hermes_desk.p015.forced import evaluate

    scores = inspect()["post_hoc_order_scores"]
    assert len(scores) == 6
    assert scores["123"] == evaluate()["panels"]["faults_disclosed"]["forced"]["correct"] == 18
    assert min(scores.values()) == 12
