import hashlib
import itertools
import json

import pytest

from calibration.boundary import experiment as e


def report():
    return e.evaluate((e.FIXTURES/"protocol.json").read_bytes(),
                      (e.FIXTURES/"protocol.sha256").read_text().strip())


@pytest.fixture(scope="module")
def r():
    return report()


def test_frozen(r):
    assert hashlib.sha256(e.canonical(r)).hexdigest()==(e.FIXTURES/"expected_report.sha256").read_text().strip()


def test_step_exhaustive():
    for energy,gate,supply,mode in itertools.product(range(7),(0,1),range(4),e.MODES):
        for command in ((0,1) if mode=="replay" else (None,)):
            x=e.step(energy,gate,supply,mode,command)
            assert x["energy_residual"]==0
            assert 0<=x["energy_after"]<=6
            assert x["intake"]+x["unaccepted_supply"]==supply
            assert 0<=x["dissipation"]<=1


def test_all_trajectories(r):
    assert len(r["boundary_runs"])==75
    assert all(x["total_balance_residual"]==0 for x in r["boundary_runs"])
    assert all(x["intake"]==0 for x in r["boundary_runs"] if x["schedule"]=="undriven")


def test_replay_observational_twin(r):
    rows={(x["schedule"],tuple(x["initial"]),x["mode"]):x for x in r["boundary_runs"]}
    assert rows["nominal",(3,1),"feedback"]["trace"]==rows["nominal",(3,1),"replay"]["trace"]
    assert rows["held_out",(3,1),"feedback"]["trace"]!=rows["held_out",(3,1),"replay"]["trace"]


def test_closure_interventions(r):
    rows={x["mode"]:x for x in r["closure"]}
    assert rows["feedback"]["two_edge_feedback_proxy"]
    assert rows["cut_gate"]["gate_to_energy_witnesses"]==0
    assert rows["cut_sensor"]["energy_to_gate_witnesses"]==0
    assert not rows["replay"]["two_edge_feedback_proxy"]
    assert not rows["fixed_open"]["two_edge_feedback_proxy"]


def test_null_controls_preserved(r):
    def total(schedule,mode):
        return sum(x["viable_steps"] for x in r["boundary_runs"]
                   if (x["schedule"],x["mode"])==(schedule,mode))
    assert total("held_out","feedback")>total("held_out","replay")
    assert total("held_out","fixed_open")>=total("held_out","feedback")
    assert total("undriven","feedback")==total("undriven","fixed_open")


def test_passive_holonomy(r):
    a,b=r["holonomy"]
    assert a["control_loop_closed"] and b["control_loop_closed"]
    assert not a["fine_observable_returned"] and a["fine_residual_squared"]==2
    assert a["coarse_squared_norm_returned"] and b["fine_observable_returned"]
    assert b["fine_residual_squared"]==0


def test_transport_inverses():
    for v in itertools.product((-1,0,1),repeat=3):
        for axis in ("x","z"):
            assert e.rotation(e.rotation(v,axis,1),axis,-1)==v


def test_representation_bounds(r):
    a,b,c,d,n,f=r["representations"]
    assert [x["exact_fraction_bound"] for x in (a,b,c,d)]==["1/8","1/4","1/2","1"]
    assert [x["absolute_error_optimum"] for x in (a,b,c,d)]==["2","1","1/2","0"]
    assert [x["minimum_worst_bucket_size"] for x in (a,b,c,d)]==[8,4,2,1]
    assert n["binary_channel"]["max_expected_exact_fraction"]=="3/8"
    assert f["binary_channel"]["max_expected_exact_fraction"]=="1/4"


@pytest.mark.parametrize("args",[(8,0,0,1),(8,9,0,1),(8,4,1,2),(4,2,2,1),(4,True,0,1)])
def test_invalid_representation(args):
    with pytest.raises(ValueError):e.representation(*args)


def test_pins_and_duplicate_states():
    raw=(e.FIXTURES/"protocol.json").read_bytes()
    with pytest.raises(ValueError):e.evaluate(raw+b" ",hashlib.sha256(raw).hexdigest())
    p=json.loads(raw);p["perturbations"].append(p["initial"])
    bad=json.dumps(p).encode()
    with pytest.raises(ValueError):e.evaluate(bad,hashlib.sha256(bad).hexdigest())


def test_predictive_abstraction(r):
    rows={x["encoder"]:x for x in r["predictive_abstraction"]}
    assert rows["joint"]["max_next_energy_set_width"]==0
    assert rows["joint"]["optimal_exact_fraction"]=="1"
    assert rows["energy"]["ambiguous_cells"]>0
    assert rows["energy"]["max_next_energy_set_width"]>0
    assert rows["energy"]["symbols"]==7 and rows["joint"]["symbols"]==14
    assert sum(sum(cell["counts"]) for cell in rows["energy"]["cells"])==56
