"""The optional permissions details describe one record, never a decision."""
import json
import subprocess
import sys

import pytest

from test_validate import REPO, add_cast, add_result, authorization, edit, repo, risk_review, write
from validate import record_digest, validate
from reproduction_checklist import report


AUTH = "authorizations/AUTH-0001.yaml"


def checklist(root):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/reproduction_checklist.py"),
         "RES-0001", "--root", str(root), "--include-authorization"],
        text=True, capture_output=True, timeout=15,
    )


def test_expiry_and_status_are_visible_without_releasing_holds(repo):
    add_result(repo, risk_class="consequential")
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    original = report("RES-0001", repo)
    assert len(original["holds"]) == 2

    def details(record):
        write(repo, AUTH, record)
        out = report("RES-0001", repo, include_authorization=True)
        assert out["tasks"][0]["done"] is False
        recorded = out["tasks"][0]["recorded"]
        assert recorded.pop("preregistration_date") == "2026-12-10"
        linked = recorded.pop("authorization_record")
        assert out == original == report("RES-0001", repo)
        return linked

    grant = dict(authorization(reviews=[risk_review("reviewer")]),
                 expires="2020-01-01", scope="Test run", boundaries=["Stop at ten", "No network"])
    initial = details(grant)
    assert initial == {
        "path": AUTH, "status": "granted", "expires": "2020-01-01",
        "scope": "Test run", "boundaries": grant["boundaries"], "digest": record_digest(grant),
        "requested_by": "claude", "authorized_by": "deep-prasad", "risk_reviews": grant["risk_reviews"],
    }
    # The standard record digest deliberately omits the top-level status.
    assert details(dict(grant, status="revoked")) == dict(initial, status="revoked")
    extended = details(dict(grant, expires="2028-02-29"))
    assert extended["digest"] != initial["digest"] and extended["expires"] == "2028-02-29"


def test_review_conditions_and_dissent_stay_with_their_reviewers(repo):
    add_cast(repo)
    add_result(repo, risk_class="consequential")
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    original = report("RES-0001", repo)
    condition = dict(risk_review("reviewer", rec="proceed-with-conditions"),
                     summary="Use only the six fictional cases.\nStop after the first discrepancy.")
    grant = authorization(reviews=[condition, risk_review("outsider")])
    write(repo, AUTH, grant)
    assert validate(repo) == []

    def check_reviews():
        run = checklist(repo)
        assert run.returncode == 0 and not run.stderr
        out = json.loads(run.stdout)
        assert out["holds"] == original["holds"] and len(out["holds"]) == 1
        assert report("RES-0001", repo) == original
        linked = out["tasks"][0]["recorded"]["authorization_record"]
        assert linked["risk_reviews"] == grant["risk_reviews"]
        assert linked["digest"] == record_digest(grant)

    check_reviews()
    # One grant can contain conflicting advice. The checklist shows both
    # entries and leaves the cross-record finding to the validator.
    grant["risk_reviews"][1] = dict(risk_review("outsider", rec="do-not-proceed"),
                                    summary="The input versions differ.")
    write(repo, AUTH, grant)
    assert "RISK" in {finding.code for finding in validate(repo)}
    check_reviews()


def test_routine_plan_can_link_a_proposal_without_an_expiry(repo):
    add_result(repo)
    unlinked = checklist(repo)
    assert unlinked.returncode == 0 and not unlinked.stderr
    assert json.loads(unlinked.stdout) == report("RES-0001", repo)
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    proposal = authorization(status="proposed")
    del proposal["expires"], proposal["authorized_by"]
    write(repo, AUTH, proposal)
    run = checklist(repo)
    assert run.returncode == 0 and not run.stderr
    out = json.loads(run.stdout)
    assert not out["holds"]
    details = out["tasks"][0]["recorded"]["authorization_record"]
    assert details["status"] == "proposed" and details["expires"] is None
    assert details["authorized_by"] is None and details["risk_reviews"] == []


@pytest.mark.parametrize("problem", [
    "missing", "wrong_id", "invalid", "wrong_case", "duplicate", "directory", "bad_scalar", "deep",
])
def test_requested_authorization_must_be_unambiguous_and_valid(repo, problem):
    add_result(repo)
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    record = authorization()
    if problem == "wrong_id":
        record["id"] = "AUTH-0002"
    if problem == "invalid":
        del record["expires"]
    if problem == "wrong_case":
        write(repo, AUTH.lower(), record)
    elif problem == "directory":
        (repo / AUTH).mkdir(parents=True)
    elif problem in ("bad_scalar", "deep"):
        value = "!!timestamp invalid" if problem == "bad_scalar" else "[" * 1200 + "]" * 1200
        write(repo, AUTH, record)
        (repo / AUTH).write_text(f"scope: {value}\n", encoding="utf-8")
    elif problem != "missing":
        write(repo, AUTH, record)
    if problem == "duplicate":
        write(repo, AUTH.replace(".yaml", ".yml"), dict(record, status="revoked"))
    run = checklist(repo)
    assert run.returncode == 2 and not run.stdout
    assert AUTH in run.stderr and "Traceback" not in run.stderr
    assert "authorization_record" not in report("RES-0001", repo)["tasks"][0]["recorded"]
