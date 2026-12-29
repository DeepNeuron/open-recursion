import copy
import json

import pytest

from calibration.flourishing import instrument as f


def protocol():
    raw = (f.FIXTURES / "protocol.json").read_bytes()
    return f.load_protocol(raw, (f.FIXTURES / "protocol.sha256").read_text().strip())


def rows():
    return {r["id"]: r for r in f.evaluate(protocol())["cases"]}


def test_frozen_digest():
    assert f.digest(f.canonical(f.evaluate(protocol()))) == (
        f.FIXTURES / "expected_report.sha256").read_text().strip()


@pytest.mark.parametrize("case,status", [
    ("passive_rock", "null_compatible"),
    ("passive_misspecification", "unexplained_residual"),
    ("external_actuator", "external_control"),
    ("internal_controller", "bounded_goal_control_candidate"),
    ("observational_twin", "unresolved"),
    ("controller_exact_charts", "bounded_goal_control_candidate"),
    ("uncertain_noise", "null_compatible"),
    ("missing_observation", "unresolved"),
    ("unmatched_environment", "unresolved"),
    ("invalid_local_closure", "null_compatible"),
    ("no_alternative_access", "unresolved"),
])
def test_control(case, status):
    assert rows()[case]["agency"]["status"] == status


def test_holonomy_counterexamples():
    r = rows()
    passive = r["passive_rock"]["identity_hypothesis"]["chart_obstruction"]
    internal = r["internal_controller"]["identity_hypothesis"]["chart_obstruction"]
    assert passive == internal
    assert passive["status"] == "obstructed"
    assert passive["face_count"] == 6
    assert passive["face_residuals"] == [0] * 6
    assert passive["max_abs_cycle"] == 3
    assert r["controller_exact_charts"]["identity_hypothesis"]["chart_obstruction"]["status"] == "glues"
    assert r["invalid_local_closure"]["identity_hypothesis"]["chart_obstruction"]["status"] == "not-a-cocycle"


def test_observational_equivalence_not_provenance():
    r = rows()
    a, b = (r[k]["agency"] for k in ("internal_controller", "observational_twin"))
    assert a["paired_contrasts"] == b["paired_contrasts"] == {"left": [-10, -6], "right": [6, 10]}
    assert a["status"] != b["status"]


def test_flourishing_kept_separate():
    r = rows()
    a = r["internal_controller"]["flourishing"]
    assert a["self_report"] == "positive" and a["discordance_flag"]
    assert a["indicators"]["option_access"] == "impaired"
    assert r["controller_exact_charts"]["flourishing"]["discordance_flag"]
    assert len(r["passive_rock"]["flourishing"]["unknown_indicators"]) == 6
    assert all(x["identity_hypothesis"]["status"] == "provisional_unadjudicated" for x in r.values())


@pytest.mark.parametrize("mutator", [
    lambda c: c["trials"]["left"].update(observed=True),
    lambda c: c["trials"]["left"].update(radius=-1),
    lambda c: c["flourishing"].update(consent=False, self_report="negative"),
    lambda c: c.update(matched_context=1),
    lambda c: c.update(topology="invented"),
    lambda c: c["flourishing"]["external"].update(viability="perfect"),
])
def test_invalid_protocol(mutator):
    p = copy.deepcopy(protocol())
    mutator(p["cases"][0])
    raw = json.dumps(p).encode()
    with pytest.raises(ValueError):
        f.load_protocol(raw, f.digest(raw))


def test_pin_mutation():
    raw = (f.FIXTURES / "protocol.json").read_bytes()
    with pytest.raises(ValueError):
        f.load_protocol(raw + b" ", f.digest(raw))
