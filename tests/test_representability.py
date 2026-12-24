import copy
import hashlib
import json
from fractions import Fraction

import pytest

from calibration.representability import experiment as e


@pytest.fixture(scope="module")
def result():
    return e.evaluate((e.FIXTURES/"protocol.json").read_bytes(),
                      (e.FIXTURES/"protocol.sha256").read_text().strip())


def rows(result):
    return {p["encoder"]:p for p in result["cases"][0]["profiles"]}


def test_pin(result):
    assert hashlib.sha256(e.canonical(result)).hexdigest()==(e.FIXTURES/"expected_report.sha256").read_text().strip()


def test_perfect_prediction_not_perfect_representation(result):
    r=rows(result)
    assert r["joint"]["prediction_fraction"]=="1"
    assert r["joint"]["state_exact_fraction"]=="1/6"
    assert r["joint"]["state_collision_pairs"]>0
    assert r["full"]["prediction_fraction"]==r["full"]["state_exact_fraction"]=="1"


def test_holonomy_distinct_from_prediction(result):
    r=rows(result)
    assert r["joint"]["holonomy"]["masked_endpoint_count"]==84
    assert r["joint_axis"]["prediction_fraction"]==r["joint"]["prediction_fraction"]
    assert r["joint_axis"]["holonomy"]["masked_endpoint_count"]==0
    assert r["joint_axis"]["state_exact_fraction"]=="1/2"
    assert r["joint_x"]["holonomy"]["undefined_loop_count"]==84
    assert r["full"]["holonomy"]["nontrivial_induced_loop_count"]==84


def test_coarse_maps_not_automatically_transportable(result):
    r=rows(result)
    assert r["joint_x"]["holonomy"]["step_defined_symbols"]!=r["joint_axis"]["holonomy"]["step_defined_symbols"]
    assert r["joint_x"]["holonomy"]["nontrivial_induced_loop_count"]==0
    assert r["joint_x"]["holonomy"]["masked_endpoint_count"]==28
    assert r["joint_axis"]["holonomy"]["well_defined_loop_count"]==84


def test_equal_budget_different_structure(result):
    r=rows(result)
    for k in ("symbols","register_bits","table_entries","sensed_fields",
              "energy_tokens_per_query","prediction_fraction","state_exact_fraction"):
        assert r["joint_x"][k]==r["joint_axis"][k]
    assert "joint_axis" in result["cases"][0]["pareto_encoders"]
    assert "joint_x" not in result["cases"][0]["pareto_encoders"]


def test_energy_coverage_not_conditionally_imputed(result):
    for case in result["cases"]:
        for p in case["profiles"]:
            for b in p["budget_trials"]:
                if b["budget"]<p["energy_tokens_per_query"]:
                    assert b["status"]=="abstain"
                    assert b["answered"]==b["correct"]==0
                    assert b["conditional_accuracy"] is None
                else:
                    assert b["answered"]==p["prediction_denominator"]
                    assert b["correct"]==p["prediction_exact"]
                    assert b["conditional_accuracy"]==p["prediction_fraction"]


def test_energy_prices_change_feasibility(result):
    r=[{x["encoder"]:x for x in c["profiles"]} for c in result["cases"]]
    assert [x["joint"]["energy_tokens_per_query"] for x in r]==[11,23,23]
    assert [x["full"]["energy_tokens_per_query"] for x in r]==[17,35,39]
    assert all(x["joint"]["prediction_fraction"]=="1" for x in r)


def test_accounting(result):
    for c in result["cases"]:
        price=c["price"]
        for r in c["profiles"]:
            assert r["energy_tokens_per_query"]==r["sensed_fields"]*price["sense"]+price["lookup"]+r["register_bits"]*price["bit_transfer"]
            assert r["offline_energy_tokens"]==r["offline_model_steps"]*price["model_step"]+r["offline_entry_writes"]*price["entry_write"]
            assert r["table_entries"]==r["symbols"]*10


def test_all_contexts_exact_ensemble(result):
    for p in rows(result).values():
        assert p["prediction_denominator"]==84*9
        assert len(p["prediction_by_context"])==9
        assert sum(x["exact"] for x in p["prediction_by_context"])==p["prediction_exact"]


def test_forgetting_not_fundamental_destruction(result):
    f=result["forgetting"]
    assert f["local_effective_forgetting"]["after"]==f["representational_forgetting"]["measurement"]==[0,0]
    assert f["local_effective_forgetting"]["globally_distinguishable"]
    assert f["fundamental_destruction"]=="not_inferred"


def test_partial_maps(result):
    task=result["forgetting"]["partial_axes"]["task"]
    other=result["forgetting"]["partial_axes"]["other"]
    assert task["composition"]["colliding_pairs"]==[["a","b"]]
    assert task["undefined_at_first"]==["d"] and task["undefined_at_second"]==["c"]
    assert other["composition"]["colliding_pairs"]==[]
    assert other["undefined_at_first"]==["c","d"]


@pytest.mark.parametrize("change",["bad_budget","negative_price","duplicate_context","duplicate_price","bool_input"])
def test_invalid_protocol(change):
    p=json.loads((e.FIXTURES/"protocol.json").read_bytes())
    if change=="bad_budget":p["budgets"]=[10,1]
    elif change=="negative_price":p["prices"][0]["sense"]=-1
    elif change=="duplicate_context":p["schedules"].append(p["schedules"][0])
    elif change=="duplicate_price":p["prices"].append(copy.deepcopy(p["prices"][0]))
    else:p["schedules"][0]=[True]
    raw=json.dumps(p).encode()
    with pytest.raises(ValueError):e.evaluate(raw,hashlib.sha256(raw).hexdigest())


def test_digest_tampering():
    raw=(e.FIXTURES/"protocol.json").read_bytes()
    with pytest.raises(ValueError):e.evaluate(raw+b" ",hashlib.sha256(raw).hexdigest())
