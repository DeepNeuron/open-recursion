"""Synthetic verification declarations. No model ancestry is inferred or measured."""
import pytest

from test_validate import (
    REPO, add_cast, add_result, edit, load_yaml, participant, record_digest, repo,
    validate, verification, write,
)
from validate import load_schemas


RESULT = "results/RES-0001.yaml"
VER = "verifications/VER-0001.yaml"


def reproduction(root, cls="cross-provider-model"):
    add_cast(root)
    add_result(root, status="reproduced")
    v = verification("VER-0001", "other-model", cls, "reproduction")
    v["target_sha256"] = record_digest(load_yaml(root / RESULT))
    return v


def findings(root):
    return sorted((f.code, f.path) for f in validate(root))


@pytest.fixture
def documented_independence(tmp_path):
    readme = (REPO / "verifications/README.md").read_text(encoding="utf-8")
    example = readme.split("```yaml\n", 1)[1].split("```", 1)[0]
    path = tmp_path / "example.yaml"
    path.write_text(example, encoding="utf-8")
    return load_yaml(path)["independence"]


def test_partial_distillation_across_providers_does_not_change_credit(repo, documented_independence):
    v = reproduction(repo)
    v["independence"] = documented_independence
    assert documented_independence["class"] == "cross-provider-model"
    assert documented_independence["lineage"]["relationship"] == "distillation"
    assert documented_independence["procedure"]["prior_outputs"] == "seen"
    write(repo, VER, v)
    assert validate(repo) == []
    edit(repo, RESULT, lambda r: r.update(status="independently-confirmed"))
    assert findings(repo) == [("CONF", RESULT)]


@pytest.mark.parametrize("section", ["lineage", "procedure"])
def test_only_the_audit_pin_becomes_stale_after_disclosure(repo, documented_independence, section):
    v = reproduction(repo)
    write(repo, VER, v)
    audit = verification("VER-0002", "outsider", "human-external", "audit", target=v["id"])
    audit["target_sha256"] = record_digest(v)
    path = "verifications/VER-0002.yaml"
    write(repo, path, audit)
    assert validate(repo) == []

    v["independence"][section] = documented_independence[section]
    write(repo, VER, v)
    assert findings(repo) == [("STALE", path)]


@pytest.mark.parametrize("provider", [None, "unregistered-lab", "outsider"])
def test_provider_problems_still_raise_ref_without_inventing_a_mismatch(repo, provider):
    v = reproduction(repo, "unknown")
    path = "participants/other-model.yaml"
    write(repo, path, participant("other-model", "model", provider))
    v["independence"]["lineage"] = {"relationship": "unknown"}
    write(repo, VER, v)
    assert findings(repo) == [("REF", path)]


@pytest.mark.parametrize("status", ["reproduced", "independently-confirmed"])
def test_lineage_cannot_excuse_a_contradictory_provider_label(repo, status):
    v = reproduction(repo, "same-provider")
    edit(repo, RESULT, lambda r: r.update(status=status))
    write(repo, VER, v)
    # Keep every finding from the credit rules in this checkout, including
    # any additional CONF finding for the missing eligible reproduction.
    before = validate(repo)
    assert any(f.code == "IND" and f.path == VER for f in before)
    if status == "independently-confirmed":
        assert any(f.code == "CONF" and f.path == RESULT for f in before)
    v["independence"]["lineage"] = {"relationship": "shared-ancestry"}
    write(repo, VER, v)
    assert validate(repo) == before


def test_multiple_model_providers_with_no_known_shared_ancestry(repo):
    v = reproduction(repo)
    write(repo, "participants/third-lab.yaml", participant("third-lab", "institution"))
    write(repo, "participants/third-model.yaml", participant("third-model", "model", "third-lab"))
    other = verification("VER-0002", "third-model", "cross-provider-model", "reproduction")
    for item in (v, other):
        item["independence"].update(
            lineage={"relationship": "no-known-shared-ancestry"},
            procedure={"method": "separate", "inputs": "separate", "prior_outputs": "not-seen"},
        )
        write(repo, f"verifications/{item['id']}.yaml", item)
    assert validate(repo) == []
    edit(repo, RESULT, lambda r: r.update(status="independently-confirmed"))
    assert findings(repo) == [("CONF", RESULT)]

    # A qualifying external reproduction still suffices without either new field.
    write(repo, "verifications/VER-0003.yaml",
          verification("VER-0003", "outsider", "human-external", "reproduction"))
    assert validate(repo) == []


@pytest.fixture(scope="module")
def schema():
    return load_schemas(REPO)["verification"]


@pytest.mark.parametrize("context", [
    {},
    {"lineage": {"relationship": "unknown"}},
    {"lineage": {"relationship": "distillation", "direction": "author-from-verifier"}},
    {"procedure": {"method": "partly-shared", "inputs": "unknown", "prior_outputs": "unknown"}},
])
def test_optional_disclosures_do_not_replace_required_evidence(schema, context):
    v = verification("VER-0001", "other-model", "unknown", "reproduction")
    v["independence"].update(context)
    assert schema.is_valid(v)
    v["evidence"] = {}
    assert not schema.is_valid(v)


@pytest.mark.parametrize("context", [
    {"lineage": {}},
    {"lineage": {"relationship": "independent"}},
    {"lineage": {"relationship": "unknown", "direction": "author-from-verifier"}},
    {"lineage": {"relationship": "no-known-shared-ancestry", "direction": "verifier-from-author"}},
    {"lineage": {"relationship": "distillation", "direction": "unspecified-party"}},
    {"lineage": {"relationship": "distillation", "source": " \t"}},
    {"lineage": {"relationship": "unknown", "correlation": 0}},
    {"procedure": {"method": "separate", "inputs": "shared"}},
    {"procedure": {"method": "separate", "inputs": "shared", "prior_outputs": "maybe"}},
])
def test_invalid_context_is_rejected(schema, context):
    v = verification("VER-0001", "other-model", "unknown", "reproduction")
    v["independence"].update(context)
    assert not schema.is_valid(v)


def test_reproduction_procedure_is_specific_to_reproduction(schema):
    v = verification("VER-0001", "other-model", "unknown", "reproduction")
    v["independence"]["procedure"] = dict(method="unknown", inputs="unknown", prior_outputs="unknown")
    assert schema.is_valid(v)
    for method in ("audit", "review"):
        v["method"] = method
        assert not schema.is_valid(v)
