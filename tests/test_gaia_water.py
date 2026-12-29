import copy
import json
import pytest

from calibration.gaia import instrument as g
from calibration.gaia.water import instrument as w


@pytest.fixture
def raw():
    return (w.FIXTURES/"protocol.json").read_bytes()


@pytest.fixture
def protocol(raw):
    return json.loads(raw)


def evaluate(p):
    data=g.canonical(p)
    return w.evaluate(data,g.digest(data))


def case(r, ident):
    return next(c for c in r["cases"] if c["id"]==ident)


def test_pins(raw):
    r=w.evaluate(raw,(w.FIXTURES/"protocol.sha256").read_text().strip())
    assert g.digest(g.canonical(r))==(w.FIXTURES/"expected_report.sha256").read_text().strip()
    assert r["authorizes_action"] is False
    assert len(r["cases"])==18


@pytest.mark.parametrize("ident,expected",[
    ("neutral","eligible_for_review"),("return-efficiency","eligible_for_review"),
    ("unreported-water","blocked"),("impossible-return","blocked"),
    ("unaccounted-tracer","blocked"),("aquifer-drawdown","blocked"),
    ("downstream-pollution","blocked"),("ecological-flow","blocked"),
    ("community-deprivation","blocked"),("community-contamination","blocked"),
    ("seasonal-dry-only","blocked"),("late-drawdown","blocked"),
    ("unknown-drought","defer"),("unknown-ontology","defer"),
    ("coercive-efficiency","blocked"),("harm-and-missing","blocked"),
    ("unknown-rights","defer"),("dilution-hides-load","blocked"),
])
def test_cases(protocol,ident,expected):
    assert case(evaluate(protocol),ident)["disposition"]==expected


def test_conservation_and_internal_transfer(protocol):
    r=evaluate(protocol)
    for c in r["cases"]:
        for world in w.WORLDS:
            if c["worlds"][world] is None:
                continue
            a=c["worlds"][world]["candidate"]
            assert a["water_residual"]==a["tracer_residual"]==0
            for t in a["periods"]:
                up,down=(t["reaches"][k] for k in w.REACHES)
                assert up["outflow"]==down["internal_transfer"]
                for row in (up,down):
                    assert row["consumption"]==row["withdrawal"]-row["return"]


def test_return_not_new_water(protocol):
    r=evaluate(protocol)
    c=case(r,"return-efficiency")
    for world in w.WORLDS:
        a=c["worlds"][world]["candidate"]
        b=r["baselines"][world]
        assert a["totals"]["external_water"]==b["totals"]["external_water"]
        assert a["totals"]["consumption"]==b["totals"]["consumption"]-8
        assert c["worlds"][world]["terminal_delta_vs_baseline"]["upstream"]==8


def test_dilution_does_not_erase_exports(protocol):
    c=case(evaluate(protocol),"dilution-hides-load")
    assert c["findings"]==[[k,"worse_than_baseline_exported_tracer"] for k in w.WORLDS]
    for v in c["worlds"].values():
        assert all(all(row["constraints"].values()) for t in v["candidate"]["periods"] for row in t["reaches"].values())


def test_invalid_trajectory_stops(protocol):
    c=case(evaluate(protocol),"unreported-water")
    for v in c["worlds"].values():
        assert not v["candidate"]["complete"]
        assert len(v["candidate"]["periods"])==1
        assert v["terminal_delta_vs_baseline"] is None
        assert "reported_balance_mismatch" in v["candidate"]["periods"][0]["reaches"]["upstream"]["physical_violations"]


def test_world_disagreement_and_missing(protocol):
    r=evaluate(protocol)
    dry=case(r,"seasonal-dry-only")
    assert {f[0] for f in dry["findings"]}=={"dry"}
    c=case(r,"harm-and-missing")
    assert c["worlds"]["dry"] is None
    assert c["findings"]
    assert c["disposition"]=="blocked"


def test_access_not_aggregate(protocol):
    c=case(evaluate(protocol),"community-deprivation")
    assert any(f[-1]=="community_access_floor" and f[-2]=="downstream" for f in c["findings"])


def test_economic_invariance(protocol):
    before=evaluate(protocol)
    for c in protocol["cases"]:
        c["economic_benefit"]=10**6
    after=evaluate(protocol)
    assert [(c["disposition"],c["findings"]) for c in before["cases"]]==[(c["disposition"],c["findings"]) for c in after["cases"]]


@pytest.mark.parametrize("gate",g.GATES)
@pytest.mark.parametrize("state,expected",[("violated","blocked"),("unknown","defer")])
def test_gate_not_offset_by_resource_gain(protocol,gate,state,expected):
    c=next(c for c in protocol["cases"] if c["id"]=="return-efficiency")
    c["gates"][gate]=state
    assert case(evaluate(protocol),c["id"])["disposition"]==expected


@pytest.mark.parametrize("mutate",[
    lambda p:p.update(scope="live"),
    lambda p:p["rain"].pop("dry"),
    lambda p:p["rain"]["dry"].pop(),
    lambda p:p["rain"]["dry"][0].update(upstream=[True,1]),
    lambda p:p["baseline"]["upstream"].update(flow=-1),
    lambda p:p["baseline"]["upstream"]["industry"].update(draw=True),
    lambda p:p["cases"].append(copy.deepcopy(p["cases"][0])),
    lambda p:p["cases"][0].update(missing_worlds=["unregistered"]),
    lambda p:p["cases"][0].update(unrepresented_axes=["", ""]),
    lambda p:p["cases"][0].update(economic_benefit=True),
    lambda p:p["cases"][0]["gates"].update(non_coercion="ok"),
    lambda p:p["cases"][1]["changes"].append(copy.deepcopy(p["cases"][1]["changes"][0])),
    lambda p:p["cases"][1]["changes"][0].update(period=True),
    lambda p:p["cases"][1]["changes"][0].update(world="unregistered"),
    lambda p:p["cases"][1]["changes"][0].update(field="unregistered"),
    lambda p:p["cases"][1]["changes"][0].update(value={"draw":1}),
])
def test_bad_protocol(protocol,mutate):
    mutate(protocol)
    with pytest.raises(ValueError):
        evaluate(protocol)


def test_absent_all_worlds_not_success(protocol):
    protocol["cases"][1]["missing_worlds"] = list(w.WORLDS)
    result = case(evaluate(protocol),"return-efficiency")
    assert result["disposition"] == "defer"
    assert all(value is None for value in result["worlds"].values())


def test_pin_mismatch(raw):
    with pytest.raises(ValueError,match="pin mismatch"):
        w.evaluate(raw,"0"*64)
