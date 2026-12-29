import hashlib
import json

import pytest

from calibration.representation_failure import experiment as e


@pytest.fixture(scope="module")
def result():
    return e.evaluate((e.FIXTURES/"protocol.json").read_bytes(),
                      (e.FIXTURES/"protocol.sha256").read_text().strip())


def worlds(r):
    return {x["world"]:x for x in r["diagnostics"]}


def bridges(r):
    return {x["case"]:x for x in r["bridge_cases"]}


def test_pin(result):
    assert hashlib.sha256(e.canonical(result)).hexdigest()==(e.FIXTURES/"expected_report.sha256").read_text().strip()


def test_conditional_diagnostics(result):
    w=worlds(result)
    assert w["gate"]["diagnostic"]==w["phase"]["diagnostic"]=="baseline_deterministic_class_insufficient"
    assert w["parameter"]["diagnostic"]=="no_baseline_structural_failure_on_fixture"
    assert w["sensor"]["diagnostic"]=="baseline_deterministic_class_insufficient"
    assert w["unresolved"]["diagnostic"]=="unresolved_even_in_declared_richer_features"
    assert w["undercovered"]["diagnostic"]=="support_gap_present"


def test_collisions_witnessed(result):
    for name in ("gate","phase","sensor"):
        w=worlds(result)[name]
        rows={r["id"]:r for r in e.dataset(name,"test")}
        for witness in w["baseline_conflicts"]["witnesses"]:
            a,b=(rows[k] for k in witness["records"])
            assert e.key(a,e.BASE)==e.key(b,e.BASE)
            assert a["target"]!=b["target"]
        assert w["baseline_conflicts"]["contradictory_cells"]>0


@pytest.mark.parametrize("name,feature",[("gate","gate"),("phase","phase")])
def test_expansion_can_resolve(result,name,feature):
    w=worlds(result)[name]
    assert w["baseline_refit"]["unconditional_accuracy"]=="5/8"
    assert w["rich_conflicts"]["contradictory_cells"]==0
    for x in w["search"]:
        if x["candidate_budget"]==6 and x["arm"]=="feature_variation":
            assert x["selected"]==feature and x["held_out"]["unconditional_accuracy"]=="1"


def test_parameter_repair_not_ontology(result):
    w=worlds(result)["parameter"]
    assert w["baseline_fixed"]["unconditional_accuracy"]=="1/4"
    assert w["baseline_refit"]["unconditional_accuracy"]=="1"
    assert all(x["selected"]=="unchanged" for x in w["search"])


def test_sensor_repair_not_ontology(result):
    w=worlds(result)["sensor"]
    assert w["baseline_refit"]["unconditional_accuracy"]=="3/5"
    assert w["audited_measurement_refit"]["unconditional_accuracy"]=="1"
    assert all(x["held_out"]["unconditional_accuracy"]=="3/5" for x in w["search"])


def test_unresolved_and_missing(result):
    w=worlds(result)
    assert w["unresolved"]["rich_conflicts"]["contradictory_cells"]>0
    assert w["unresolved"]["baseline_refit"]["unconditional_accuracy"]=="1/2"
    assert w["undercovered"]["baseline_refit"]["conditional_accuracy"] is None
    assert w["undercovered"]["baseline_refit"]["coverage"]=="0"


def test_validation_selection_not_test(result):
    for w in result["diagnostics"]:
        for x in w["search"]:
            cs=x["candidates"]
            best=max(range(len(cs)),key=lambda i:(cs[i]["validation"]["correct"],
                         cs[i]["validation"]["answered"],-len(cs[i]["fields"]),-i))
            assert x["selected"]==cs[best]["proposal"]
            assert x["evaluated_candidates"]==x["candidate_budget"]+1
            assert x["unique_tables"]<=x["evaluated_candidates"]


def test_distractor_is_not_generalization(result):
    w=worlds(result)["gate"]
    d=next(x for x in w["fixed_expansion_controls"] if x["fields"][-1]=="distractor")
    assert d["held_out"]["unconditional_accuracy"]!="1"


def test_gluing_separate(result):
    assert [x["status"] for x in result["gluing_controls"]]==["glues","obstructed","not-a-cocycle"]


@pytest.mark.parametrize("case,surplus",[("reciprocal",60),("one_way",30),("refusal",0),
    ("withdrawn",0),("challenge",0),("partial",20),("lossy",0),("wrong",-60),
    ("recipient_refusal",0)])
def test_bridge_controls(result,case,surplus):
    b=bridges(result)[case]
    assert b["joint_surplus_correct"]==surplus
    assert all(x["native_task_preserved"]["unconditional_accuracy"]=="1" for x in b["directions"])


def test_permission_gates(result):
    for name in ("refusal","withdrawn","challenge","recipient_refusal"):
        for d in bridges(result)[name]["directions"]:
            assert d["extension_table_entries"]==0
            assert d["bridge_only"]["answered"]==0
            assert d["bridge_only"]["conditional_accuracy"] is None
            assert d["agreement"]=="unavailable"


def test_partial_and_lossy_not_imputed(result):
    for d in bridges(result)["partial"]["directions"]:
        assert d["bridge_only"]["coverage"]=="1/2"
    for d in bridges(result)["lossy"]["directions"]:
        assert d["bridge_only"]["coverage"]=="0"
        assert d["mapping_status"]=="collision_not_invertible"


def test_wrong_mapping_not_consent_failure(result):
    for d in bridges(result)["wrong"]["directions"]:
        assert d["agreement"]=="agreed" and d["surplus_correct"]==-30
        assert d["mapping_status"]=="stipulated_wrong_semantics"


@pytest.mark.parametrize("change",["duplicate_seed","bad_budget","boolean_seed","unknown_field"])
def test_invalid_protocol(change):
    p=json.loads((e.FIXTURES/"protocol.json").read_bytes())
    if change=="duplicate_seed":p["seeds"]=[1,1]
    elif change=="bad_budget":p["budgets"]=[7]
    elif change=="boolean_seed":p["seeds"]=[True]
    else:p["other"]=1
    raw=json.dumps(p).encode()
    with pytest.raises(ValueError):e.evaluate(raw,hashlib.sha256(raw).hexdigest())


def test_tamper():
    raw=(e.FIXTURES/"protocol.json").read_bytes()
    with pytest.raises(ValueError):e.evaluate(raw+b" ",hashlib.sha256(raw).hexdigest())
