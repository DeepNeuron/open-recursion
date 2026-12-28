import random
import shutil
import pytest

from calibration.hermes_desk.p054 import protocol as p, score


def rows(f):
    return [(c, f(c), 1) for c in p.panel()]


def test_frozen():
    cs = list(p.panel())
    assert len(set(cs)) == len(cs) == p.CALLS == 732
    assert len(set(map(p.prompt,cs))) == 122
    assert p.digest() == "76aaad4e55ce6c525525f46f8699899517ec2046f207ef87495615a941848b61"
    assert tuple(i for i in range(8) if p.truth(4,i)) == (2,3)
    assert len({p.payload(c)["grammar"] for c in cs}) == 1


def test_exact_matched_baseline():
    for c in p.panel():
        if c.arm == 3 and c.form != 1:
            assert p.payload(c) == p.prior.payload(p.prior.Case(c.seat,16+c.item,c.form//2))
        if c.arm == 4:
            prefix = "Known result: This proof "
            result = "compiles." if c.item in (2,3) else "fails to compile."
            assert p.prompt(c).replace(prefix+result+"\n","") == p.prompt(c._replace(arm=3))


def test_opposites():
    for a in range(5):
        for i in range(8):
            x,y,z = [p.gold(p.Case(0,a,i,f)) for f in range(3)]
            assert x != y == z
    assert p.prompt(p.Case(0,1,0,1)).endswith("The lamp is not off.\nIs the lamp not on?")
    assert p.gold(p.Case(0,1,0,1)) == 0


@pytest.mark.parametrize("raw",[0,1,2])
def test_constant(raw):
    d,_ = score.pool(rows(lambda _: raw))
    for a in d["arms"].values():
        assert a["triples"] == 0
        for pair in a["pairs"].values():
            assert pair["blocks"] == 0
            assert sum(pair[t]["correct"] for t in ("positive","negative")) == 0


def test_always_predict_failure():
    d,_ = score.pool(rows(lambda c: int(c.form != 0)))
    for a in p.ARMS[2:]:
        r = d["arms"][a]
        assert r["triples"] == 36
        assert r["pairs"]["not"]["blocks"] == 0
    assert score.verdict(d) == "inconclusive"


def test_match_within_role_and_proof():
    # Some readers answer only successes, others only failures.
    def split(c):
        return p.gold(c) if p.truth(c.arm,c.item) == bool(c.seat%2) else 2
    d,_ = score.pool(rows(split))
    m = d["arms"]["proof_outcome"]["pairs"]["not"]
    assert m["positive"]["correct"] == 6 and m["negative"]["correct"] == 18
    assert m["blocks"] == 0
    # Answers can also be split across styles in the same role.
    d,_ = score.pool(rows(lambda c: p.gold(c) if c.item in (2,7) else 2))
    assert d["arms"]["proof_outcome"]["pairs"]["not"]["blocks"] == 0


@pytest.mark.parametrize("arm,outcome",[(-1,"inconclusive"),(3,"refutes"),(4,"supports")])
def test_direction(arm,outcome):
    d,_ = score.pool(rows(lambda c: p.gold(c) if c.arm == arm else 1))
    assert score.verdict(d) == outcome
    m = d["contrasts"]["proof_to_supplied"]["not"]
    assert m["gain"] == 12*(arm == 4) and m["loss"] == 12*(arm == 3)


def test_malformed():
    r = rows(p.gold)
    for bad in (r[:-1],r+r[:1],r[:1]+r[:-1],rows(lambda c: True),rows(lambda c: -1)):
        with pytest.raises(ValueError):
            score.pool(bad)
    assert p.parse("No","length") == p.parse("Yes!","stop") == p.parse(None,"stop") == 2


@pytest.mark.skipif(not shutil.which("lean"), reason="dedicated Lean workflow")
def test_private_rescoring():
    rng = random.Random(5754)
    for f in (p.gold,lambda c: rng.randrange(3),lambda c: p.gold(c) if c.arm == 4 else 1):
        assert len(score.vector(score.release(rows(f)))) == 149


def test_public_replay():
    from calibration.hermes_desk.p054 import replay
    rng = random.Random(123)
    for size in [2,3]:
        for _ in range(32):
            d,_ = score.pool(rows(lambda c: rng.randrange(size)))
            assert len(list(replay.claims(d))) == 22
    for f in [p.gold,lambda c: 1,lambda c: 2]:
        d,_ = score.pool(rows(f))
        list(replay.claims(d))


def test_inconsistent_margins():
    import copy
    from calibration.hermes_desk.p054 import replay
    d,_ = score.pool(rows(p.gold))
    for k,v in [("valid",143),("triples",47),("yes",0),("hits",143)]:
        bad = copy.deepcopy(d)
        bad["arms"]["fact"][k] = v
        with pytest.raises(ValueError):
            list(replay.claims(bad))
    bad = copy.deepcopy(d)
    bad["contrasts"]["proof_to_supplied"]["not"].update(both=11,gain=1)
    with pytest.raises(ValueError):
        list(replay.claims(bad))
    d["arms"]["fact"]["pairs"]["opposite"]["positive"].update(correct=23,no_no=1)
    with pytest.raises(ValueError):
        list(replay.claims(d))


def test_released_counts():
    import json
    from calibration.hermes_desk.p054 import replay
    d = json.loads((score.HERE/"pooled.json").read_text())
    list(replay.claims(d))
    assert score.verdict(d) == "inconclusive"
    assert d["controls"] == {"valid":12, "hits":9, "perfect":3}
    assert all(a["valid"] == 144 for a in d["arms"].values())
    assert d["contrasts"]["proof_to_supplied"]["not"]["neither"] == 12
    assert d["contrasts"]["fact_to_negated"]["opposite"] == {
        "neither":16,"gain":0,"loss":7,"both":1}
    assert d["arms"]["fact"]["pairs"]["not"]["blocks"] == 0
    a = d["arms"]["proof_outcome"]
    assert a["triples"] == a["pairs"]["not"]["positive"]["correct"] == 5
    assert a["pairs"]["not"]["negative"]["correct"] == 0
