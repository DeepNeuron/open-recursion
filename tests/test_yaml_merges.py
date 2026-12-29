"""YAML defaults must give the same record and pin across PyYAML versions."""
import pytest

from test_validate import (  # noqa: F401
    add_cast, add_result, load_yaml, main, record_digest, repo, validate, verification, write,
)


@pytest.mark.parametrize("defaults", [
    "[{outcome: refutes}, {outcome: supports}]",
    "[&base {outcome: refutes}, {outcome: supports}, *base]",
    "[&base {outcome: refutes}, {<<: *base, outcome: supports}]",
])
def test_first_default_wins_and_keeps_verification_current(repo, capsys, defaults):
    add_cast(repo)
    add_result(repo, outcome="refutes")
    path = repo / "results/RES-0001.yaml"
    original = load_yaml(path)
    pin = record_digest(original)
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, "verifications/VER-0001.yaml", dict(review, target_sha256=pin))

    text = path.read_text(encoding="utf-8").replace("outcome: refutes", f"<<: {defaults}")
    path.write_text(text, encoding="utf-8")
    assert load_yaml(path) == original
    assert main(["--digest", str(path)]) == 0
    assert capsys.readouterr().out.strip() == pin
    assert validate(repo) == []


def test_explicit_fields_override_merged_defaults(tmp_path):
    path = tmp_path / "defaults.yaml"
    path.write_text(
        "base: &base {outcome: refutes, summary: first}\n"
        "defaults: &defaults [*base, {summary: second, status: reported}]\n"
        "result: {outcome: inconclusive, <<: *defaults, '<<': literal}\n"
        "other: {<<: *base, summary: local}\n", encoding="utf-8")
    data = load_yaml(path)
    assert data["result"] == {"outcome": "inconclusive", "summary": "first",
                              "status": "reported", "<<": "literal"}
    assert data["other"] == {"outcome": "refutes", "summary": "local"}


@pytest.mark.parametrize("text", [
    "<<: [not-a-mapping]",
    "<<: {id: one, id: two}",
    "<<: {id: one}\n<<: {id: two}",
    "!!merge {}: {id: one}",
    "!!merge other: {id: one}\n<<: {id: two}",
    "&cycle {<<: *cycle}",
])
def test_invalid_merges_cannot_be_pinned(tmp_path, capsys, text):
    path = tmp_path / "record.yaml"
    path.write_text(text, encoding="utf-8")
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out and "Invalid YAML" in output.err
