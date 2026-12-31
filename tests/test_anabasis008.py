"""Publication replay and adversarial controls for ANABASIS-008."""
import pytest

from research.anabasis008 import audit, experiment as ex, forecast, infer


def test_first_observations():
    result = audit.score(*(audit.pinned(k) for k in audit.PINS))
    assert ex.canonical(result) == (ex.HERE/"report.json").read_text()
    assert (result["calibration_misses"],result["traces"],result["bits"]) == (0,252,40320)
    assert {k:v["bits"] for k,v in result["errors"].items()} == {
        "absolute":0, "independent":0, "pooled":1506, "atomic":4332,
        "reserve":444, "always":22806}
    for setting in result["settings"].values():
        assert setting["recovered_traces"] == 20
        assert setting["masked_common_word"] == dict(bit_errors=294,distinct=6,trace_errors=5)
    assert result["private_B_wrong_traces"] == {"left":18,"right":12}


def test_unique_private_minima_refute_the_registered_conjunction():
    models = audit.pinned("forecast")["models"]
    assert [len(models[k]["channels"]) for k in ("left","right","joint")] == [3,3,2]
    assert all(len(m["minimum"]) == 1 and not m["affine"] for m in models.values())
    assert models["joint"]["minimum"][0] == (
        models["left"]["minimum"][0]+models["right"]["minimum"][0])


def test_relabel_and_reverse_order():
    seed = audit.pinned("seed")
    data = seed["left"]+seed["right"]
    lookup = dict(zip("ABC","CAB",strict=True))
    renamed = [[lookup[x],*row] for x,*row in reversed(data)]
    original = infer.inverse(data)
    assert infer.search(renamed) == infer.inverse(renamed) == {
        c:{lookup[x]:d for x,d in effects.items()} for c,effects in original.items()}


def test_safe_transitions_do_not_select_the_boundary():
    seed = audit.pinned("seed")
    channels = audit.pinned("forecast")["selected"]
    for cmd,u,v,r,s,bit in seed["left"]+seed["right"]:
        for law in forecast.LAWS:
            assert list(infer.predict(channels,(u,v),cmd,law)) == [str(bit)]
        for c in channels:
            before = infer.apply(c["coeff"],(u,v))
            after = infer.apply(c["coeff"],(r,s))
            assert before > 1 and after == before-c["effect"][cmd]
    # At (x,y)=(1,0), u=2, v=5. The three laws now disagree.
    assert ["".join(infer.predict(channels,(2,5),"BA",law))
            for law in ("independent","atomic","reserve")] == ["10","01","00"]


def test_streaming_without_future_commands():
    channels = audit.pinned("forecast")["selected"]
    def stream():
        yield "A"
        raise RuntimeError("future requested")
    prediction = infer.predict(channels,(2,5),stream())
    assert next(prediction) == "1"
    with pytest.raises(RuntimeError,match="future"):
        next(prediction)


def test_richer_language_still_needs_anchor():
    # Adding one to both balances leaves each observed decrement unchanged.
    seed = audit.pinned("seed")
    channels = audit.pinned("forecast")["selected"]
    for cmd,u,v,r,s,_ in seed["left"]+seed["right"]:
        for c in channels:
            f = lambda a,b: infer.apply(c["coeff"],(a,b))+1
            assert f(u,v)-f(r,s) == c["effect"][cmd]
    assert "".join(infer.predict(channels,(0,0),"A")) == "0"
    assert "".join(infer.predict(channels,(5,27),"A")) == "1"


def test_tamper_and_failure_visible():
    seed, plan, rows = [audit.pinned(k) for k in audit.PINS]
    rows[0] = "0"+rows[0][1:]
    assert audit.score(seed,plan,rows)["errors"]["independent"]["bits"] == 1
    plan["streams"]["independent"] = "changed"
    with pytest.raises(ValueError,match="forecast"):
        audit.score(seed,plan,rows)
    with pytest.raises(ValueError,match="underdetermined"):
        infer.inverse(seed["left"][:1])
    with pytest.raises(ValueError,match="successful"):
        infer.search([["A",1,2,3,4,0]])
