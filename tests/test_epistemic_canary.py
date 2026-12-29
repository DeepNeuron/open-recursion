"""Sovereign-0 frozen responses. No inference or training."""
import pytest
from calibration.epistemic_canary.replay import analyze, census, read, score, validate

def test_complete_census():
    results = census()
    assert sorted(w for *_, ws in results["histogram"] for w in ws) == [
        f"{i:04b}" for i in range(16)]
    assert results["collisions"] == [[2,2,[0,2]]]
    for h,b,o,s,words in results["histogram"]:
        for w in words:
            aa, ab, ba, bb = map(int,w)
            assert (h,b,o,s) == (aa+ab+2-ba-bb, aa*ab+(1-ba)*(1-bb),
                                 (aa^ab)+(ba^bb), (aa^ba)+(ab^bb))

def test_controls():
    assert [score(w,"1100") for w in ("0000","0101","1100","0011")] == [
        (2,1,0,0),(2,0,2,0),(4,2,0,2),(0,0,0,2)]

def test_traces():
    runs = analyze(validate(read("order.ecanary.json")),read("traces.json"))
    assert len(runs)==24
    assert sum(r["scores"][-1][0]==12 for r in runs.values())==23
    assert runs["pilot/42-relu-source"]["returned"]==24
    assert runs["pilot/73-silu-last"]["retention"] is None
    assert runs["longer/42-relu-source"]["scores"][-1]==(12,6,0,0)
    assert runs["longer/42-relu-last"]["scores"][-1]==(12,0,12,0)
    assert max(r["scores"][-1][1] for r in runs.values())==6

@pytest.mark.parametrize("mutation",["wrong key","broken swap","duplicated","missing","order"])
def test_spec_attack(mutation):
    spec=read("order.ecanary.json")
    rows=spec["cases"]
    if mutation=="wrong key": rows[0]["expected"]="blue"
    if mutation=="broken swap": rows[0]["ba"]=rows[0]["ab"]
    if mutation=="duplicated": rows[1]=rows[0]
    if mutation=="missing": rows.pop()
    if mutation=="order": rows.reverse()
    with pytest.raises(ValueError): validate(spec)

@pytest.mark.parametrize("mutation",["tie","omit","fake time","retention","NaN","extra","truncated"])
def test_trace_attack(mutation):
    key=validate(read("order.ecanary.json"))
    data=read("traces.json")
    r=data["longer/42-relu-last"]
    if mutation=="tie": r["choices"][1]="?"*24
    if mutation=="omit": r["choices"].pop()
    if mutation=="fake time": r["steps"][2]+=1
    if mutation=="retention": r["lag1"]=0.0
    if mutation=="NaN": r["mean_gap"]=float("nan")
    if mutation=="extra": data["other"]=r
    if mutation=="truncated": r["choices"][0]="0"*20
    with pytest.raises(ValueError): analyze(key,data)
