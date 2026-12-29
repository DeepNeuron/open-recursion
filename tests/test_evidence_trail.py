import json
import os
import subprocess
import sys

from test_validate import (
    REPO, add_cast, add_result, codes, edit, load_yaml, pinned_reproduction,
    record_digest, repo, verification, write,
)


def run(root, *args, result="RES-0001", output="utf-8"):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/evidence_trail.py"), result, "--root", str(root), *args],
        env={**os.environ, "PYTHONIOENCODING": output},
        capture_output=True, encoding=output.split(":")[0], check=False,
    )


def test_trace_shows_links_pins_and_disagreement(repo):
    add_result(repo)
    digest = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    for number, pin, outcome in [(1, digest, "confirms"), (2, "0" * 64, "disputes"), (3, None, "partial")]:
        vid = f"VER-{number:04}"
        entry = verification(vid, "reviewer", "human-affiliated", method="reproduction")
        entry["outcome"] = outcome
        if pin is not None:
            entry["target_sha256"] = pin
        write(repo, f"verifications/{vid}.yaml", entry)
    write(repo, "verifications/VER-0004.yaml",
          verification("VER-0004", "reviewer", "human-affiliated", target="H-0001"))

    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["preregistration"]["id"] == "PRE-0001"
    assert report["hypothesis"]["available"]
    assert report["mixed_recorded_outcomes"]
    assert report["gaps"] == []
    assert [row["pin_status"] for row in report["verifications"]] == ["matches", "stale", "unpinned"]
    assert report["verifications"][0]["declared_independence"] == "human-affiliated"
    rendered = run(repo).stdout
    assert "[H-0001](hypotheses/H-0001.yaml)" in rendered
    assert "both confirms and disputes" in rendered
    header, reviews = rendered.split("## Direct verifications")
    assert f"**Result SHA-256** — ` {digest} `" in header
    first, rest = reviews.split("- [VER-0002]")
    second, third = rest.split("- [VER-0003]")
    assert f"**Target SHA-256** — ` {digest} `" in first
    assert f"**Target SHA-256** — ` {'0' * 64} `" in second
    assert "**Target SHA-256**" not in third


def test_ascii_output_keeps_a_readable_result_successful(repo):
    add_result(repo)
    result = run(repo, output="ascii:strict")
    assert result.returncode == 0, result.stderr
    assert "-- reported, supports" in result.stdout
    assert not result.stderr


def test_lossy_output_preserves_source_text_and_literal_escapes(repo):
    add_result(repo)
    notes = ["Δ `value` 🚀", r"\u0394 `value` \U0001f680"]
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(deviations_from_prereg=notes))
    rendered = run(repo, output="ascii:replace")
    assert rendered.returncode == 0, rendered.stderr
    assert f"- *Escaped* `` {ascii(notes[0])} ``" in rendered.stdout
    assert f"- `` {notes[1]} ``" in rendered.stdout
    data = json.loads(run(repo, "--format", "json", output="ascii:replace").stdout)
    assert data["result"]["deviations_from_prereg"] == notes


def test_markdown_checks_round_trip_even_when_encoding_succeeds(tmp_path):
    # CP932 accepts both characters but decodes them as the same character.
    verification_row = verification("VER-0001", "reviewer", "human-affiliated")
    verification_row.update(findings="〜", not_checked="～")
    write(tmp_path, "verifications/VER-0001.yaml", verification_row)
    proc = run(tmp_path, output="cp932:replace")
    assert proc.returncode == 1 and not proc.stderr
    assert f"**Findings** -- *Escaped* ` {ascii('〜')} `" in proc.stdout
    assert "**Not checked** -- ` ～ `" in proc.stdout


def test_gap_with_an_ascii_escape_survives_stateful_output(tmp_path):
    from evidence_trail import markdown, trace

    report = trace(tmp_path, "RES-0001")
    # ESC can switch character sets even though it is an ASCII character.
    report["gaps"].append("Invalid verification filename: verifications/\x1b.yaml")
    text = markdown(report, encoding="iso2022_jp")
    assert r"verifications/\x1b.yaml" in text
    assert text.encode("iso2022_jp").decode("iso2022_jp") == text


def test_linked_versions_can_change_while_the_result_pin_matches(repo):
    from evidence_trail import markdown, trace

    add_result(repo)
    plan = "prereg/PRE-0001.yaml"
    hyp = "hypotheses/H-0001.yaml"
    result = load_yaml(repo / "results/RES-0001.yaml")
    write(repo, hyp, {
        "id": "H-0001", "class": "scientific-hypothesis", "status": "proposed",
        "statement": "A synthetic claim", "falsification_criteria": [],
        "provenance": result["provenance"],
    })
    digest = record_digest(result)
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, "verifications/VER-0001.yaml", dict(review, target_sha256=digest))

    def snapshot():
        report = trace(repo, result["id"])
        assert report["result"]["digest"] == digest
        assert report["verifications"][0]["pin_status"] == "matches"
        for key, path in (("preregistration", plan), ("hypothesis", hyp)):
            expected = record_digest(load_yaml(repo / path))
            assert report[key]["digest"] == expected
            assert expected in markdown(report)
        return report

    original = snapshot()
    edit(repo, plan, lambda p: p.update(analysis_plan="A different analysis"))
    revised = snapshot()
    assert revised["preregistration"]["digest"] != original["preregistration"]["digest"]
    assert revised["preregistration"]["risk_class"] == "routine"
    assert "declared risk: routine" in markdown(revised)
    assert revised["hypothesis"] == original["hypothesis"]

    edit(repo, hyp, lambda h: h.update(status="abandoned"))
    abandoned = snapshot()
    assert abandoned["hypothesis"] == dict(original["hypothesis"], status="abandoned")
    assert "abandoned" in markdown(abandoned)

    (repo / hyp).unlink()
    partial = trace(repo, result["id"])
    assert partial["preregistration"] == revised["preregistration"]
    assert not partial["hypothesis"]["available"]
    assert "digest" not in partial["hypothesis"] and "status" not in partial["hypothesis"]
    assert original["hypothesis"]["digest"] not in markdown(partial)


def test_historical_and_current_pins_follow_the_validator(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    path = "results/RES-0001.yaml"
    original = (repo / "verifications/VER-0001.yaml").read_bytes()

    def statuses():
        proc = run(repo, "--format", "json")
        assert proc.returncode == 0, proc.stderr
        report = json.loads(proc.stdout)
        assert report["result"]["digest"] == record_digest(load_yaml(repo / path))
        return [v["pin_status"] for v in report["verifications"]]

    assert statuses() == ["matches"]
    edit(repo, path, lambda r: r.update(status="retracted", retraction_reason="Wrong units."))
    current = verification("VER-0002", "outsider", "human-external", method="reproduction")
    current["target_sha256"] = record_digest(load_yaml(repo / path))
    write(repo, "verifications/VER-0002.yaml", current)
    assert statuses() == ["historical", "matches"]
    assert not codes(repo)
    rendered = run(repo).stdout
    assert "pin: historical" in rendered and "pin: matches" in rendered
    assert "no credit for the current record" in rendered
    assert "Wrong units." in rendered

    edit(repo, path, lambda r: r.update(retraction_reason="Wrong input file."))
    assert statuses() == ["historical", "stale"]
    rendered = run(repo).stdout
    assert "Wrong input file." in rendered and "Wrong units." not in rendered
    assert codes(repo) == {"STALE"}

    edit(repo, path, lambda r: r.update(summary="A different claim."))
    assert statuses() == ["stale", "stale"]
    assert "pin: historical" not in run(repo).stdout
    assert codes(repo) == {"STALE"}
    assert (repo / "verifications/VER-0001.yaml").read_bytes() == original


def test_trail_reuses_the_original_digest_only_within_one_scan(repo, monkeypatch):
    from evidence_trail import trace

    add_result(repo)
    path = "results/RES-0001.yaml"
    original = record_digest(load_yaml(repo / path))
    edit(repo, path, lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    current = record_digest(load_yaml(repo / path))
    for i, pin in enumerate((original, current, "0" * 64, original), 1):
        vid = f"VER-{i:04d}"
        row = verification(vid, "outsider", "human-external")
        write(repo, f"verifications/{vid}.yaml", dict(row, target_sha256=pin))

    calls = []

    def counted(record):
        digest = record_digest(record)
        calls.append(digest)
        return digest

    monkeypatch.setattr("validate.record_digest", counted)
    monkeypatch.setattr("evidence_trail.record_digest", counted)
    report = trace(repo, "RES-0001")
    assert [v["pin_status"] for v in report["verifications"]] == [
        "historical", "matches", "stale", "historical",
    ]
    linked = [report[key]["digest"] for key in ("preregistration", "hypothesis")]
    assert calls == [current, *linked, original]

    edit(repo, path, lambda r: r.update(summary="Corrected summary"))
    calls.clear()
    report = trace(repo, "RES-0001")
    assert [v["pin_status"] for v in report["verifications"]] == ["stale"] * 4
    assert calls[1:3] == linked
    assert len(calls) == 4 and original not in calls and current not in calls


def test_active_record_with_a_reason_gets_no_historical_exception(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(retraction_reason="Wrong units."))
    rendered = run(repo).stdout
    assert "pin: stale" in rendered
    assert "Retraction reason" not in rendered
    assert "retraction_reason" not in json.loads(run(repo, "--format", "json").stdout)["result"]
    assert {"STALE", "CONF"} <= codes(repo)


def test_retraction_reason_is_literal_and_visible_without_a_verification(repo):
    add_result(repo)
    reason = "Wrong units.\n## Gaps\n[link](example.org)"
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(
        status="retracted", retraction_reason=reason, deviations_from_prereg=["One case omitted."]))
    report = json.loads(run(repo, "--format", "json").stdout)
    assert report["result"]["retraction_reason"] == reason
    assert report["verifications"] == []
    rendered = run(repo).stdout
    assert "Retraction reason" in rendered
    assert "` Wrong units. ## Gaps [link](example.org) `" in rendered
    assert "\n## Gaps" not in rendered
    assert rendered.index("Wrong units.") < rendered.index("One case omitted.")


def test_deviations_remain_visible_without_the_plan(repo):
    add_result(repo)
    path = "results/RES-0001.yaml"
    notes = ["Recorded after collection.", "Case 2\nwas withdrawn.", "Recorded after collection."]
    edit(repo, path, lambda d: d.update(deviations_from_prereg=notes))
    (repo / "prereg/PRE-0001.yaml").unlink()
    original = (repo / path).read_bytes()
    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["result"]["deviations_from_prereg"] == notes
    assert report["result"]["digest"] == record_digest(load_yaml(repo / path))
    assert report["gaps"] == ["Missing prereg/PRE-0001.yaml"]
    rendered = run(repo).stdout
    assert rendered.count("Recorded after collection.") == 2
    assert rendered.index("Recorded after collection.") < rendered.index("Case 2 was withdrawn.")
    assert rendered.index("Case 2 was withdrawn.") < rendered.index("## Direct verifications")
    assert (repo / path).read_bytes() == original


def test_empty_declaration_is_distinct_from_an_unavailable_result(repo):
    add_result(repo)
    result = json.loads(run(repo, "--format", "json").stdout)["result"]
    assert result["deviations_from_prereg"] == []
    assert "No deviations declared." in run(repo).stdout
    missing = run(repo, result="RES-9999")
    assert missing.returncode == 1
    assert "No deviations declared." not in missing.stdout


def test_missing_result_keeps_direct_verifications(tmp_path):
    check_unavailable_target(tmp_path, "Missing results/RES-0001.yaml")


def test_invalid_result_keeps_direct_verifications(tmp_path):
    write(tmp_path, "results/RES-0001.yaml", {"id": "RES-0001"})
    check_unavailable_target(tmp_path, "Invalid record: results/RES-0001.yaml")


def test_unreadable_result_keeps_direct_verifications(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results/RES-0001.yaml").write_text("id: [", encoding="utf-8")
    check_unavailable_target(tmp_path, "Unreadable YAML: results/RES-0001.yaml")


def check_unavailable_target(tmp_path, gap):
    dispute = verification("VER-0001", "outsider", "human-external")
    dispute.update(outcome="disputes", target_sha256="a" * 64, findings="The total differs.")
    write(tmp_path, "verifications/VER-0001.yaml", dispute)
    write(tmp_path, "verifications/VER-0002.yaml", verification("VER-0002", "second", "unknown"))
    write(tmp_path, "verifications/VER-0003.yaml",
          verification("VER-0003", "third", "unknown", target="RES-0002"))

    proc = run(tmp_path, "--format", "json")
    assert proc.returncode == 1, proc.stderr
    report = json.loads(proc.stdout)
    assert report["gaps"] == [gap]
    assert not report["result"]["available"] and "digest" not in report["result"]
    assert report["preregistration"] is report["hypothesis"] is None
    first, second = report["verifications"]
    assert first["id"] == "VER-0001" and first["target_sha256"] == dispute["target_sha256"]
    assert first["pin_status"] == "target-unavailable"
    assert second["id"] == "VER-0002" and second["pin_status"] == "unpinned"
    assert report["mixed_recorded_outcomes"]

    rendered = run(tmp_path)
    assert rendered.returncode == 1, rendered.stderr
    assert "(unavailable)" in rendered.stdout and "pin: target-unavailable" in rendered.stdout
    assert "The total differs." in rendered.stdout and "VER-0003" not in rendered.stdout
    assert "No readable direct verifications" not in rendered.stdout
    assert "**Result SHA-256**" not in rendered.stdout
    assert f"**Target SHA-256** — ` {dispute['target_sha256']} `" in rendered.stdout


def test_model_versions_stay_with_their_records_and_require_opt_in(tmp_path):
    add_result(tmp_path)
    write(tmp_path, "hypotheses/H-0001.yaml", {
        "id": "H-0001", "class": "scientific-hypothesis", "status": "proposed",
        "statement": "A synthetic claim", "falsification_criteria": [],
        "provenance": {"author": "claude", "date": "2026-12-10", "limitation_origin": "unknown"},
    })
    for path, version in (("results/RES-0001.yaml", "result-model"),
                          ("prereg/PRE-0001.yaml", "plan-model"),
                          ("hypotheses/H-0001.yaml", "hypothesis-model")):
        edit(tmp_path, path, lambda r: r["provenance"].update(model_version=version))

    review = verification("VER-0001", "reviewer", "human-affiliated")
    review["provenance"].update(author="other-model", model_version="draft `v2`\n## Gaps",
                                notes="private-notes", session="private-session")
    write(tmp_path, "verifications/VER-0001.yaml", review)
    write(tmp_path, "verifications/VER-0002.yaml",
          verification("VER-0002", "reviewer", "human-affiliated"))

    normal = run(tmp_path, "--format", "json")
    detailed = run(tmp_path, "--format", "json", "--include-model-versions")
    assert detailed.returncode == 0, detailed.stderr
    report = json.loads(detailed.stdout)
    first, second = report["verifications"]
    assert first["verifier"] == "reviewer" and first["record_author"] == "other-model"
    assert "record_model_version" not in second
    assert first.pop("record_model_version") == "draft `v2`\n## Gaps"
    for key, version in (("result", "result-model"), ("preregistration", "plan-model"),
                         ("hypothesis", "hypothesis-model")):
        assert report[key].pop("record_model_version") == version
    assert report == json.loads(normal.stdout)

    rendered = run(tmp_path, "--include-model-versions")
    assert rendered.returncode == 0, rendered.stderr
    assert "private-" not in detailed.stdout + rendered.stdout
    assert "**Result model version** — ` result-model `" in rendered.stdout
    assert "**Preregistration model version** — ` plan-model `" in rendered.stdout
    assert "**Hypothesis model version** — ` hypothesis-model `" in rendered.stdout
    before, after = rendered.stdout.split("- [VER-0002]")
    assert "**Record model version** — `` draft `v2` ## Gaps ``" in before
    assert "model version" not in after
    assert "model version" not in run(tmp_path).stdout


def test_missing_result_keeps_a_blank_review_model_version_distinct_from_omission(tmp_path):
    review = verification("VER-0001", "reviewer", "human-affiliated")
    review["provenance"]["model_version"] = ""
    write(tmp_path, "verifications/VER-0001.yaml", review)
    output = run(tmp_path, "--include-model-versions")
    assert output.returncode == 1
    assert output.stdout.count("model version") == 1
    assert "**Record model version** — _Blank entry_" in output.stdout


def test_direct_verifications_keep_their_own_date_and_limitation_origin(tmp_path):
    from evidence_trail import markdown, trace

    # Even if the result is missing, the two review records are available.
    for number, origin in enumerate(("unknown", "declared-constraint"), start=1):
        vid = f"VER-{number:04}"
        review = verification(vid, "reviewer", "human-affiliated")
        review["provenance"].update(
            date=f"2026-12-0{number}", limitation_origin=origin,
            session="private-session", notes="private-notes",
        )
        write(tmp_path, f"verifications/{vid}.yaml", review)

    report = trace(tmp_path, "RES-0001")
    rows = report["verifications"]
    assert [(r["record_date"], r["limitation_origin"]) for r in rows] == [
        ("2026-12-01", "unknown"), ("2026-12-02", "declared-constraint"),
    ]
    text = markdown(report)
    first, second = text.split("- [VER-0002]")
    assert "**Record date** — ` 2026-12-01 `" in first
    assert "**Limitation origin** — ` unknown `" in first
    assert "**Record date** — ` 2026-12-02 `" in second
    assert "**Limitation origin** — ` declared-constraint `" in second
    assert "private-" not in text + json.dumps(report)


def test_verifier_and_drafting_participants_have_separate_roles(repo):
    from evidence_trail import markdown, trace

    add_result(repo)
    add_cast(repo)
    review = verification("VER-0001", "reviewer", "human-affiliated")
    review["target_sha256"] = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    path = "verifications/VER-0001.yaml"
    write(repo, path, review)
    original = trace(repo, "RES-0001")
    review["provenance"].update(
        author="outsider", requested_by="claude", drafted_with=["other-model", "reviewer"],
        session="private-session", notes="private-notes",
    )
    write(repo, path, review)
    assert not codes(repo)
    revised = trace(repo, "RES-0001")
    before, = original["verifications"]
    after, = revised["verifications"]
    assert before["verifier"] == before["record_author"] == "reviewer"
    assert "requested_by" not in before and "drafted_with" not in before
    assert after == dict(before, record_author="outsider", requested_by="claude",
                         drafted_with=["other-model", "reviewer"])
    assert after["pin_status"] == "matches"
    text = markdown(revised)
    assert "**Record author** — ` outsider `" in text
    assert "**Requested by** — ` claude `" in text
    assert "**Drafted with** — ` other-model, reviewer `" in text
    assert "private-" not in text + json.dumps(revised)


def test_omitted_and_empty_drafting_lists_stay_distinct(tmp_path):
    from evidence_trail import markdown, trace

    for vid in ("VER-0001", "VER-0002"):
        row = verification(vid, "reviewer", "human-affiliated")
        if vid == "VER-0002":
            row["provenance"]["drafted_with"] = []
        write(tmp_path, f"verifications/{vid}.yaml", row)
    report = trace(tmp_path, "RES-0001")
    first, second = report["verifications"]
    assert "drafted_with" not in first and second["drafted_with"] == []
    left, right = markdown(report).split("- [VER-0002]")
    assert "Drafted with" not in left and "**Drafted with** — _Empty list_" in right


def test_same_class_can_have_different_independence_justifications(tmp_path):
    add_result(tmp_path)
    reasons = ["Different providers.\nShared `teacher`.", "Different providers. Lineage unknown."]
    for number, reason in enumerate(reasons, 1):
        vid = f"VER-{number:04}"
        entry = verification(vid, "other-model", "cross-provider-model")
        entry["independence"]["justification"] = reason
        write(tmp_path, f"verifications/{vid}.yaml", entry)

    rows = json.loads(run(tmp_path, "--format", "json").stdout)["verifications"]
    assert [r["independence_justification"] for r in rows] == reasons
    assert all(r["declared_independence"] == "cross-provider-model" for r in rows)
    first, second = run(tmp_path).stdout.split("- [VER-0002]")
    assert "**Independence justification** — `` Different providers. Shared `teacher`. ``" in first
    assert "Lineage unknown." in second and "teacher" not in second


def test_lineage_and_procedure_stay_with_the_declaring_verifier(tmp_path):
    from evidence_trail import _verification_row, markdown, trace

    add_result(tmp_path)
    report = trace(tmp_path, "RES-0001")
    entries = [verification(f"VER-{i:04}", "other-model", "cross-provider-model", "reproduction")
               for i in range(1, 4)]
    lineage = {"relationship": "distillation", "direction": "verifier-from-author",
               "source": "Release notes.\n## Gaps", "notes": "Shared `teacher`."}
    procedure = {"method": "separate", "inputs": "shared", "prior_outputs": "seen",
                 "notes": "New code.\nSame table."}
    entries[0]["independence"].update(lineage=lineage, procedure=procedure)
    entries[1]["independence"]["procedure"] = dict(procedure, prior_outputs="not-seen", inputs="unknown")
    report["verifications"] = [_verification_row(entry, "unpinned") for entry in entries]
    first, second, third = report["verifications"]
    assert first["lineage"] == lineage and first["procedure"] == procedure
    assert "lineage" not in second and second["procedure"]["prior_outputs"] == "not-seen"
    assert "lineage" not in third and "procedure" not in third
    before, rest = markdown(report).split("- [VER-0002]")
    middle, after = rest.split("- [VER-0003]")
    assert "**Model lineage** — ` distillation `" in before
    assert "**Lineage direction** — ` verifier-from-author `" in before
    assert "**Lineage source** — ` Release notes. ## Gaps `" in before
    assert "**Lineage notes** — `` Shared `teacher`. ``" in before
    assert "**Method overlap** — ` separate `" in before
    assert "**Input overlap** — ` shared `" in before
    assert "**Prior outputs** — ` seen `" in before
    assert "**Procedure notes** — ` New code. Same table. `" in before
    assert "**Model lineage**" not in middle and "**Prior outputs** — ` not-seen `" in middle
    assert "**Input overlap** — ` unknown `" in middle
    assert "**Model lineage**" not in after and "**Prior outputs**" not in after


def test_log_and_ci_references_stay_with_their_verification(tmp_path):
    add_result(tmp_path)
    first = verification("VER-0001", "reviewer", "human-affiliated", method="reproduction")
    first.update(target_sha256="b" * 64, evidence={"log_sha256": "a" * 64})
    second = verification("VER-0002", "outsider", "human-external", method="reproduction")
    second["evidence"] = {"ci_run": "run-537", "notes": "Subset only.\n## Gaps"}
    write(tmp_path, "verifications/VER-0001.yaml", first)
    write(tmp_path, "verifications/VER-0002.yaml", second)

    rows = json.loads(run(tmp_path, "--format", "json").stdout)["verifications"]
    assert [row["evidence"] for row in rows] == [first["evidence"], second["evidence"]]
    assert rows[0]["target_sha256"] == "b" * 64 and rows[0]["pin_status"] == "stale"
    before, after = run(tmp_path).stdout.split("- [VER-0002]")
    assert f"**Log SHA-256** — ` {'a' * 64} `" in before and "run-537" not in before
    assert "**Log SHA-256**" not in after and "**CI run** — ` run-537 `" in after
    assert "**Evidence notes** — ` Subset only. ## Gaps `" in after


def test_verification_notes_stay_with_their_own_outcome(tmp_path):
    add_result(tmp_path)
    first = verification("VER-0001", "reviewer", "human-affiliated")
    first.update(findings="Recomputed the mean.", not_checked="Variance.\n`Outliers`.")
    second = verification("VER-0002", "outsider", "human-external")
    second.update(outcome="disputes", findings="Different sample.\n## Gaps")
    write(tmp_path, "verifications/VER-0001.yaml", first)
    write(tmp_path, "verifications/VER-0002.yaml", second)

    report = json.loads(run(tmp_path, "--format", "json").stdout)
    a, b = report["verifications"]
    assert a["findings"] == first["findings"] and a["not_checked"] == first["not_checked"]
    assert b["findings"] == second["findings"] and "not_checked" not in b
    assert report["mixed_recorded_outcomes"]

    rendered = run(tmp_path).stdout
    before, after = rendered.split("- [VER-0002]")
    assert "verifier: ` reviewer `" in before and "verifier: ` outsider `" in after
    assert "**Findings** — ` Recomputed the mean. `" in before
    assert "**Not checked** — `` Variance. `Outliers`. ``" in before
    assert "**Not checked**" not in after
    assert "**Findings** — ` Different sample. ## Gaps `\n\nRecorded outcomes" in after


def test_blank_verification_note_is_distinct_from_an_omitted_one(tmp_path):
    add_result(tmp_path)
    entry = verification("VER-0001", "reviewer", "human-affiliated")
    entry["not_checked"] = " \t"
    write(tmp_path, "verifications/VER-0001.yaml", entry)
    rendered = run(tmp_path).stdout
    assert "**Not checked** — _Blank entry_" in rendered
    assert "**Findings**" not in rendered
    row = json.loads(run(tmp_path, "--format", "json").stdout)["verifications"][0]
    assert row["not_checked"] == " \t" and "findings" not in row


def test_deviation_text_cannot_add_report_sections(repo):
    add_result(repo)
    notes = ["\n## Gaps\n```\n[link](example.org)", "\t ", "\x1b[31mtext"]
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(deviations_from_prereg=notes))
    rendered = run(repo).stdout
    assert "- ```` ## Gaps ``` [link](example.org) ````" in rendered
    assert "\n## Gaps" not in rendered and "\x1b" not in rendered
    assert "Blank entry" in rendered and "No deviations declared." not in rendered


def test_missing_prereg_and_invalid_verification_are_visible(repo):
    add_result(repo)
    (repo / "prereg/PRE-0001.yaml").unlink()
    (repo / "verifications/VER-0001.yaml").write_text("target: [", encoding="utf-8")
    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["hypothesis"] is None
    assert report["verifications"] == []
    assert report["gaps"] == ["Missing prereg/PRE-0001.yaml", "Unreadable YAML: verifications/VER-0001.yaml"]


def test_missing_result_and_bad_id_have_distinct_exit_codes(repo):
    missing = run(repo, "--format", "json", result="RES-9999")
    assert missing.returncode == 1
    assert not json.loads(missing.stdout)["result"]["available"]
    invalid = run(repo, result="../RES-0001")
    assert invalid.returncode == 2
    assert "invalid result ID" in invalid.stderr


def test_json_surrogate_pair_preserves_the_result_pin(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(summary=r"Launch 🚀 vs literal \ud83d\ude80"))
    pinned_reproduction(repo)
    path = repo / "results/RES-0001.yaml"
    record = load_yaml(path)
    # The default JSON encoder writes the rocket as two Unicode escapes.
    path.write_text(json.dumps(record), encoding="utf-8")
    assert load_yaml(path) == record
    assert not codes(repo)

    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["result"]["digest"] == record_digest(record)
    assert report["verifications"][0]["pin_status"] == "matches"


def test_check_scope_distinguishes_otherwise_identical_verifications(repo):
    add_result(repo)
    entry = verification("VER-0001", "reviewer", "human-affiliated", method="review")
    entry["outcome"] = "confirms"

    for checked in (["provenance"], ["semantic-correctness", "completeness"]):
        entry["checked"] = checked
        write(repo, "verifications/VER-0001.yaml", entry)
        structured = run(repo, "--format", "json")
        rendered = run(repo)
        assert structured.returncode == 0, structured.stderr
        assert rendered.returncode == 0, rendered.stderr
        assert json.loads(structured.stdout)["verifications"][0]["checked"] == checked
        assert f"review, confirms; checked: {', '.join(checked)};" in rendered.stdout


def test_missing_verification_directory_is_distinct_from_an_empty_one(tmp_path):
    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))

    missing = run(tmp_path, "--format", "json")
    assert missing.returncode == 0, missing.stderr
    report = json.loads(missing.stdout)
    assert report["hypothesis"]["available"]
    assert report["verifications"] == []
    assert report["gaps"] == ["Missing verifications/"]
    assert "## Gaps\n\n- Missing verifications/" in run(tmp_path).stdout

    (tmp_path / "verifications").mkdir()
    empty = run(tmp_path, "--format", "json")
    assert empty.returncode == 0, empty.stderr
    assert json.loads(empty.stdout) == {**report, "gaps": []}


def test_disappearing_verification_directory_stops_report(repo, monkeypatch, capsys):
    from pathlib import Path

    import evidence_trail
    import pytest

    add_result(repo)
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, "verifications/VER-0001.yaml", dict(review, outcome="disputes"))
    iterdir = Path.iterdir

    def move_before_listing(path):
        if path == repo / "verifications":
            path.rename(repo / "moved")
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", move_before_listing)
    with pytest.raises(SystemExit) as stopped:
        evidence_trail.main(["RES-0001", "--root", str(repo), "--format", "json"])
    captured = capsys.readouterr()
    assert stopped.value.code == 2 and not captured.out
    assert "verifications" in captured.err


def _check_listing_change(tmp_path, monkeypatch, capsys, change):
    from pathlib import Path

    import evidence_trail
    import pytest

    iterdir = Path.iterdir

    def change_after_listing(path):
        entries = list(iterdir(path))
        if path == tmp_path / "verifications":
            change(path)
        return iter(entries)

    add_result(tmp_path)
    monkeypatch.setattr(Path, "iterdir", change_after_listing)
    with pytest.raises(SystemExit) as stopped:
        evidence_trail.main(["RES-0001", "--root", str(tmp_path), "--format", "json"])
    captured = capsys.readouterr()
    assert stopped.value.code == 2 and not captured.out
    assert "verifications" in captured.err and "changed" in captured.err


def test_swapped_verification_directory_stops_report(tmp_path, monkeypatch, capsys):
    import os

    directory = tmp_path / "verifications"
    replacement = tmp_path / "replacement"
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(directory, "VER-0001.yaml", dict(review, outcome="disputes"))
    write(replacement, "VER-0001.yaml", dict(review, outcome="confirms"))
    # Identical names and timestamps need not mean the same directory.
    stamp = directory.stat().st_mtime_ns
    os.utime(replacement, ns=(stamp, stamp))

    def swap(path):
        path.rename(tmp_path / "original")
        replacement.rename(path)

    _check_listing_change(tmp_path, monkeypatch, capsys, swap)


def test_new_dispute_after_listing_stops_report(tmp_path, monkeypatch, capsys):
    import os

    (tmp_path / "verifications").mkdir()

    def add(path):
        review = verification("VER-0001", "reviewer", "human-affiliated")
        write(path, "VER-0001.yaml", dict(review, outcome="disputes"))
        # Make the change observable even on a coarse filesystem.
        os.utime(path, (1_600_000_000, 1_600_000_000))

    _check_listing_change(tmp_path, monkeypatch, capsys, add)


def test_failed_verification_scan_does_not_emit_an_empty_report(tmp_path):
    add_result(tmp_path)
    (tmp_path / "verifications").write_text("not a directory", encoding="utf-8")
    for args in [(), ("--format", "json")]:
        proc = run(tmp_path, *args)
        assert proc.returncode == 2
        assert "verifications" in proc.stderr
        assert "Traceback" not in proc.stderr
        assert proc.stdout == ""


def test_misnamed_reviews_are_gaps_and_never_count_as_evidence(tmp_path):
    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    directory = tmp_path / "verifications"
    write(directory, "VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    other = verification("VER-0002", "outsider", "human-external")
    other["outcome"] = "disputes"
    write(directory, "VER-0002.yml", other)
    # A bad suffix with a valid sibling's stem must not cause a second read.
    write(directory, "VER-0001.bak", other)
    write(directory, "[copy](review).yaml", other)
    (directory / "README.md").write_text("Notes", encoding="utf-8")

    proc = run(tmp_path, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert not report["mixed_recorded_outcomes"]
    assert sorted(report["gaps"]) == [
        "Invalid verification filename: verifications/%5Bcopy%5D%28review%29.yaml",
        "Invalid verification filename: verifications/VER-0001.bak",
        "Invalid verification filename: verifications/VER-0002.yml",
    ]
    assert "verifications/VER-0002.yml" in run(tmp_path).stdout

    write(directory, "VER-0002.yaml", other)
    assert json.loads(run(tmp_path, "--format", "json").stdout)["mixed_recorded_outcomes"]


def test_readme_directory_is_a_gap_not_a_source_of_reviews(tmp_path):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    directory = tmp_path / "verifications"
    write(directory, "VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    dispute = verification("VER-0002", "outsider", "human-external")
    dispute["outcome"] = "disputes"
    write(directory, "README.md/VER-0002.yaml", dispute)

    report = evidence_trail.trace(tmp_path, "RES-0001")
    assert report["gaps"] == ["Expected a regular file: verifications/README.md"]
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert not report["mixed_recorded_outcomes"]


def test_broken_verification_directory_link_is_a_scan_error(tmp_path):
    if sys.platform == "win32":
        import pytest
        pytest.skip("symlink creation may require privileges")

    add_result(tmp_path)
    (tmp_path / "verifications").symlink_to("absent", target_is_directory=True)
    proc = run(tmp_path, "--format", "json")
    assert proc.returncode == 2
    assert "verifications" in proc.stderr
    assert proc.stdout == ""


def test_reference_names_must_match_even_on_case_insensitive_filesystems(tmp_path, monkeypatch):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    (tmp_path / "verifications").mkdir()

    # Simulate a case-insensitive open even on Linux CI.
    def load_case_insensitive(path):
        for entry in path.parent.iterdir():
            if entry.name.lower() == path.name.lower():
                return load_yaml(entry)
        raise FileNotFoundError(path)

    monkeypatch.setattr(evidence_trail, "load_yaml", load_case_insensitive)
    for key, rel in (("result", "results/RES-0001.yaml"),
                     ("preregistration", "prereg/PRE-0001.yaml"),
                     ("hypothesis", hypothesis)):
        path = tmp_path / rel
        alias = path.rename(path.with_name(path.name.lower()))
        report = evidence_trail.trace(tmp_path, "RES-0001")
        assert not report[key]["available"]
        assert report["gaps"] == [
            f"Skipped {alias.relative_to(tmp_path).as_posix()} (expected {path.name})",
            f"Missing {rel}",
        ]
        alias.rename(path)
        assert evidence_trail.trace(tmp_path, "RES-0001")["gaps"] == []


def test_directory_case_matters_even_if_the_filesystem_accepts_it(tmp_path):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    write(tmp_path, "verifications/VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    baseline = evidence_trail.trace(tmp_path, "RES-0001")
    assert not baseline["gaps"] and len(baseline["verifications"]) == 1

    for name, field in (("results", "result"), ("prereg", "preregistration"),
                        ("hypotheses", "hypothesis"), ("verifications", "verifications")):
        directory = tmp_path / name
        alias = directory.rename(tmp_path / name.title())
        report = evidence_trail.trace(tmp_path, "RES-0001")
        assert f"Skipped {alias.name} (expected {name}/)" in report["gaps"]
        if name == "verifications":
            assert "Missing verifications/" in report["gaps"]
            assert not report[field]
        else:
            assert not report[field]["available"]
        alias.rename(directory)
        assert evidence_trail.trace(tmp_path, "RES-0001") == baseline


def test_second_verification_directory_does_not_hide_a_gap(tmp_path, monkeypatch):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    write(tmp_path, "verifications/VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    # A case-sensitive tree can contain both names. Simulate its listing on any host.
    original = type(tmp_path).iterdir

    def listing(path):
        yield from original(path)
        if path == tmp_path:
            yield path / "Verifications"

    monkeypatch.setattr(type(tmp_path), "iterdir", listing)
    report = evidence_trail.trace(tmp_path, "RES-0001")
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert report["gaps"] == ["Skipped Verifications (expected verifications/)"]
    assert report["gaps"][0] in evidence_trail.markdown(report)


def test_trail_names_case_conflicts_only_for_referenced_files(tmp_path, monkeypatch):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    (tmp_path / "verifications").mkdir()
    baseline = evidence_trail.trace(tmp_path, "RES-0001")

    # Include aliases before and after the real files, even on a disk that
    # only stores one spelling. No skipped path needs to be readable.
    original = type(tmp_path).iterdir

    def listing(path):
        if path == tmp_path / "results":
            yield path / "res-0001.yaml"
            yield path / "RES-0002.YAML"
        yield from original(path)
        if path == tmp_path / "results":
            yield path / "RES-0001.YAML"
        if path == tmp_path / "prereg":
            yield path / "pre-0001.yaml"
        if path == tmp_path / "hypotheses":
            yield path / "H-0001.YAML"

    monkeypatch.setattr(type(tmp_path), "iterdir", listing)
    report = evidence_trail.trace(tmp_path, "RES-0001")
    gaps = [
        "Skipped results/RES-0001.YAML (expected RES-0001.yaml)",
        "Skipped results/res-0001.yaml (expected RES-0001.yaml)",
        "Skipped prereg/pre-0001.yaml (expected PRE-0001.yaml)",
        "Skipped hypotheses/H-0001.YAML (expected H-0001.yaml)",
    ]
    assert report == {**baseline, "gaps": gaps}
    rendered = evidence_trail.markdown(report)
    assert all(gap in rendered for gap in gaps)


def test_linked_yml_copies_are_gaps_and_never_replace_yaml_records(tmp_path):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    result = load_yaml(tmp_path / "results/RES-0001.yaml")
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(tmp_path, "verifications/VER-0001.yaml", dict(review, target_sha256=record_digest(result)))
    baseline = evidence_trail.trace(tmp_path, "RES-0001")
    assert not baseline["gaps"] and baseline["verifications"][0]["pin_status"] == "matches"

    write(tmp_path, "results/RES-0001.yml",
          dict(result, status="retracted", retraction_reason="Wrong units"))
    # The scan should only inspect names, even if the extra paths cannot be read as files.
    for rel in ("prereg/pre-0001.YML", "hypotheses/H-0001.yml",
                "results/RES-0002.yml", "results/RES-0001.yml.bak"):
        (tmp_path / rel).mkdir()

    report = evidence_trail.trace(tmp_path, "RES-0001")
    gaps = [
        "Skipped results/RES-0001.yml (expected RES-0001.yaml)",
        "Skipped prereg/pre-0001.YML (expected PRE-0001.yaml)",
        "Skipped hypotheses/H-0001.yml (expected H-0001.yaml)",
    ]
    assert report == {**baseline, "gaps": gaps}
    assert all(gap in evidence_trail.markdown(report) for gap in gaps)

    (tmp_path / "results/RES-0001.yaml").unlink()
    missing = evidence_trail.trace(tmp_path, "RES-0001")
    assert not missing["result"]["available"]
    assert missing["gaps"] == [
        "Skipped results/RES-0001.yml (expected RES-0001.yaml)",
        "Missing results/RES-0001.yaml",
    ]
    assert all(gap in evidence_trail.markdown(missing) for gap in missing["gaps"])


def test_padded_target_is_a_gap_not_a_direct_verification(repo):
    import evidence_trail

    add_cast(repo)
    add_result(repo)
    pinned_reproduction(repo)
    review = verification("VER-0002", "reviewer", "human-affiliated")
    review["outcome"] = "disputes"
    review["target_sha256"] = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    path = repo / "verifications/VER-0002.yaml"
    write(repo, "verifications/VER-0002.yaml", review)
    # A YAML literal block keeps its last line break unless explicitly stripped.
    block = path.read_text(encoding="utf-8").replace("target: RES-0001", "target: |\n  RES-0001")
    path.write_text(block, encoding="utf-8")
    assert load_yaml(path)["target"] == "RES-0001\n"

    report = evidence_trail.trace(repo, "RES-0001")
    gap = "Skipped verifications/VER-0002.yaml (whitespace around target RES-0001)"
    assert report["gaps"] == [gap]
    assert gap in evidence_trail.markdown(report)
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert not report["mixed_recorded_outcomes"]

    path.write_text(block.replace("target: |", "target: |-"), encoding="utf-8")
    exact = evidence_trail.trace(repo, "RES-0001")
    assert exact["gaps"] == []
    assert exact["mixed_recorded_outcomes"]
    assert [v["pin_status"] for v in exact["verifications"]] == ["matches", "matches"]


def test_target_whitespace_gap_is_specific_to_the_requested_id(repo):
    import evidence_trail

    add_result(repo)
    for index, target in enumerate(["\u00a0RES-0001\t", "RES-0002\n", "res-0001", "PRE-0001"], 1):
        vid = f"VER-{index:04d}"
        write(repo, f"verifications/{vid}.yaml",
              verification(vid, "reviewer", "human-affiliated", target=target))
    report = evidence_trail.trace(repo, "RES-0001")
    assert report["verifications"] == []
    assert report["gaps"] == [
        "Skipped verifications/VER-0001.yaml (whitespace around target RES-0001)",
    ]
