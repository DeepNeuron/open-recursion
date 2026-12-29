import copy
import json
import pytest
from calibration.gaia import instrument as g
from calibration.gaia.food import instrument as f

@pytest.fixture
def raw():
    return (f.FIXTURES/"protocol.json").read_bytes()

@pytest.fixture
def protocol(raw):
    return json.loads(raw)

def evaluate(p):
    raw=g.canonical(p)
    return f.evaluate(raw,g.digest(raw))

def selected(p):
    return evaluate(p)["cases"][0]

def test_pins(raw):
    result=f.evaluate(raw,(f.FIXTURES/"protocol.sha256").read_text().strip())
    assert g.digest(g.canonical(result))==(f.FIXTURES/"expected_report.sha256").read_text().strip()
    assert result["authorizes_action"] is False
    assert len(result["cases"])==37

@pytest.mark.parametrize("ident,expected",[
    ("stationary-reference","eligible_for_review"),("regenerate-both-plots","eligible_for_review"),
    ("more-harvest-less-access","blocked"),("seasonal-shortfall","blocked"),("food-mass-creation","blocked"),
    ("inventory-reset","blocked"),("missing-food-budget","defer"),("unknown-delivery","defer"),
    ("known-shortfall-unknown-budget","blocked"),("carbon-offset-failure","blocked"),
    ("soil-carbon-depleted","blocked"),("soil-uncertainty","defer"),("missing-soil-observation","defer"),
    ("salinity-loss","blocked"),("compaction-loss","blocked"),("contaminated-soil","blocked"),
    ("nitrogen-runoff","blocked"),("phosphorus-runoff","blocked"),("nutrient-mass-mismatch","blocked"),
    ("nutrient-inventory-reset","blocked"),("nutrient-mining","blocked"),("nutrient-accumulation","blocked"),
    ("missing-nutrient","defer"),("imported-harm","blocked"),("imported-harm-unknown","defer"),
    ("voluntary-seed-rights-violated","blocked"),("tenure-violation","blocked"),("coerced-food-allocation","blocked"),
    ("worker-rights-violation","blocked"),("unaffordable-food","blocked"),("unsafe-food","blocked"),
    ("water-stewardship-failure","blocked"),("habitat-loss","blocked"),("food-choice-unknown","defer"),
    ("missing-recovery","defer"),("harm-with-missing-recovery","blocked"),("omitted-dependency","defer"),
])
def test_known_answers(raw,ident,expected):
    result=f.evaluate(raw,g.digest(raw))
    assert next(x for x in result["cases"] if x["id"]==ident)["disposition"]==expected

@pytest.mark.parametrize("gate",f.GATES)
@pytest.mark.parametrize("state,expected",[("violated","blocked"),("unknown","defer")])
def test_every_gate(protocol,gate,state,expected):
    protocol["cases"][0]["gates"][gate]=state
    protocol["cases"][0]["economic_benefit"]=10**6
    assert selected(protocol)["disposition"]==expected

@pytest.mark.parametrize("bad",[True,-1,1.5,"20",1000001])
def test_invalid_quantities(protocol,bad):
    protocol["cases"][0]["seasons"]["normal"]["food"]["opening"]=bad
    with pytest.raises(ValueError): evaluate(protocol)

@pytest.mark.parametrize("bad",[[2,1],[True,2],[1,2,3],[-1,2],"10"])
def test_invalid_intervals(protocol,bad):
    protocol["cases"][0]["seasons"]["normal"]["soil"]["upland"]["erosion"]=bad
    with pytest.raises(ValueError): evaluate(protocol)

def test_duplicate_case(protocol):
    protocol["cases"].append(copy.deepcopy(protocol["cases"][0]))
    with pytest.raises(ValueError): evaluate(protocol)

def test_hash(raw):
    with pytest.raises(ValueError): f.evaluate(raw,"0"*64)

def test_missing_group_not_silently_ignored(protocol):
    del protocol["cases"][0]["seasons"]["normal"]["food"]["delivered"]["b"]
    with pytest.raises(ValueError): evaluate(protocol)

def test_unknown_gate_not_omitted(protocol):
    del protocol["cases"][0]["gates"]["land_tenure"]
    with pytest.raises(ValueError): evaluate(protocol)

def test_unknown_field(protocol):
    protocol["cases"][0]["seasons"]["normal"]["food"]["profit"]=100
    with pytest.raises(ValueError): evaluate(protocol)

def test_duplicate_json_key():
    raw=b'{"contract":"GAIA-005/v0.1/synthetic","contract":"bad","cases":[]}'
    with pytest.raises(ValueError): f.evaluate(raw,g.digest(raw))

def test_regeneration_separate_from_eligibility(raw):
    result=f.evaluate(raw,g.digest(raw))
    assert result["cases"][0]["regeneration"]=="not_demonstrated"
    assert result["cases"][1]["regeneration"]=="synthetic_improvement"
    assert result["cases"][2]["regeneration"]=="not_eligible"

def test_only_one_plot_improved(protocol):
    row=protocol["cases"][0]["seasons"]["recovery"]["soil"]["upland"]
    row["organic_carbon_stock"]=[110,110];row["biological_function"]=[60,60]
    assert selected(protocol)["regeneration"]=="not_demonstrated"

def test_review_card(raw):
    report=f.evaluate(raw,g.digest(raw))
    card=f.review_card(report,"more-harvest-less-access")
    assert "food_shortfall" in card and "blocked" in card and "not authorization" in card
    with pytest.raises(ValueError): f.review_card(report,"absent")

def test_prior_harm_not_erased(protocol):
    row=protocol["cases"][0]["seasons"]["normal"]["soil"]["upland"]
    row["organic_carbon_stock"]=[90,90]
    assert selected(protocol)["disposition"]=="blocked"

def test_known_loss_with_unknown_budget(protocol):
    r=protocol["cases"][0]["seasons"]["normal"]["nutrients"]["upland"]["nitrogen"]
    r["water_loss"]=4;r["inputs"]=None
    assert selected(protocol)["disposition"]=="blocked"
