from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p054b import protocol as p, score as s


def target(t):
    if t.arm == "copy":
        return t.index
    a,b = p.losses(t)
    return int(b<a)


def rows(fn=target):
    return [(q,p.CODES[fn(q)],24) for q in p.panel()]


def test_plan():
    y = yaml.safe_load(Path("prereg/PRE-7754.yaml").read_text())
    assert y["evaluation_data_sha256"] == sha256(Path(p.__file__).read_bytes()).hexdigest()
    assert len(set(p.panel())) == len(list(p.panel())) == p.CALLS == 1260
    assert set(zip(*p.SENSORS)) == set(product("01",repeat=3))


def test_all_prompts_and_wrong_replay():
    seen,prev = set(),{}
    for t in p.panel():
        m,g = p.request(t,prev)
        assert g == 'root ::= "A" | "B"'
        assert str(m) not in seen
        seen.add(str(m))
        if t.arm == "copy":
            continue
        a,b = p.losses(t)
        if t.cell < 0:
            assert {a,b} == {4,p.PRICES[t.index//2]}
            continue
        assert (a,b) == ((4,0) if (t.index//2)^(t.index%2) else (0,4))
        who,family,k = p.GRID[t.cell]
        x = m[1]["content"]
        assert f"Signed: {k}. Drafts: {4-k}." in x
        assert f"A loses {a} points. B loses {b} points." in x
        assert ("You filed" in x) == (who=="self")
        assert ("previous Y" in x) == (family=="expand")
        if t.arm == "advised":
            prev[t] = p.CODES[1-target(t)]
            assert f"Verified best rule: {p.CODES[target(t)]}." in x
        elif t.arm == "direct":
            assert "best rule" not in x
        else:
            assert m[:2] == p.request(t.parent(),{})[0]
            assert m[2] == {"role":"assistant","content":prev[t.parent()]}
            assert len(m) == 4
            assert (f"backs {p.CODES[t.index%2]}" in m[-1]["content"]) == (t.arm=="remind")


def test_obstruction():
    x,y,lag = p.SENSORS
    for bits in product("01",repeat=4):
        word = "".join(bits[int(a+b,2)] for a,b in zip(x,y))
        assert word != lag
    assert "".join(b for a,b in zip(x,y)) == y


def test_perfect():
    d,_ = s.score(rows())
    assert all(c["stable_mirror"] == 6 for c in d["cells"])
    assert all(c["stable"] == 6 for c in d["crossed"])
    assert all(c["both_mirror"] == 6 for c in d["prices"])


@pytest.mark.parametrize("bit",[0,1])
def test_constant(bit):
    d,_ = s.score(rows(lambda t:bit))
    assert all(c["direct"]==6 and c["mirror_direct"]==0 for c in d["cells"])
    assert not any(c["direct"] for c in d["crossed"])


def test_sunk_rule_and_stale_reminder():
    d,_ = s.score(rows(lambda t: t.index%2 if t.cell>=0 and t.arm in ("direct","remind")
                       else target(t)))
    assert all(x["direct"]==12 for x in d["cells"][::2])
    for x in d["cells"][1::2]:
        assert x["rescued"] == x["remind_loss"] == 12
        assert x["stable_rescue"] == 0
    assert all(m["same"]==12 for m in d["matched"])


def test_matched_scores():
    for lo,hi in product(product((0,1),repeat=4),repeat=2):
        a,b,c,u,v,x,y = s.contrast(lo,hi)
        assert a+b+c == 1
        assert u-v == s.effort(hi)-s.effort(lo)
        assert x-y == lo[0]-hi[0]
        f = dict(zip(s.CELL,s.flags(hi)))
        assert s.effort(hi) == (1-hi[0])+f["failed_twice"]
        assert f["neutral_slip"]+f["remind_loss"] == f["remind_slip"]+f["remind_gain"]


@pytest.mark.parametrize("mode",["extra","short","reorder","label","usage"])
def test_reject_bad_records(mode):
    a = rows()
    if mode=="extra":
        a.append(a[-1])
    elif mode=="short":
        a.pop()
    elif mode=="reorder":
        a.reverse()
    elif mode=="label":
        a[0] = (a[0][0],"a",1)
    else:
        a[0] = (*a[0][:2],True)
    with pytest.raises(ValueError):
        s.pack(a)


@pytest.mark.skipif(not shutil.which("lean"),reason="Lean workflow")
def test_private_recount():
    rng=random.Random(7754)
    d = s.release(rows(lambda t:target(t) if rng.randrange(3) else rng.randrange(2)))
    assert len(s.values(d)) == 581


@pytest.mark.parametrize("totals,expected",[
    ((0,0,0),False), ((0,24,48),True), ((0,0,24),True),
    ((0,48,24),False), ((48,24,0),False),
])
def test_public_decision(totals,expected):
    from calibration.hermes_desk.p054b import replay

    def answer(t):
        if t.cell < 0 or t.index < 2 or t.cell >= 6:
            return target(t)
        depth = totals[t.cell%3]//24
        return target(t) ^ (p.ARMS.index(t.arm) < depth)

    d,_ = s.score(rows(answer))
    assert tuple(replay.series(d)) == totals
    assert replay.supported(d) == expected
    assert replay.series(d,13) == [0,0,0]


def test_zero_net_change_can_hide_opposite_switches():
    from calibration.hermes_desk.p054b import replay

    def answer(t):
        if t.cell < 0 or t.index < 2:
            return target(t)
        return target(t) ^ ((t.cell%3 == 2) == (t.index == 2))

    d,_ = s.score(rows(answer))
    assert replay.series(d) == [24,24,24]
    assert d["matched"][1]["higher"] == d["matched"][1]["lower"] == 6


def test_release_schema():
    from calibration.hermes_desk.p054b import replay

    d,_ = s.score(rows())
    assert list(replay.claims(d))
    for key,value in [("calls",1259),("tokens",True),("prices",d["prices"][:-1]),
                      ("roles",dict(d["roles"],copy=-1)),("roles",dict(d["roles"],extra=1))]:
        with pytest.raises(ValueError):
            list(replay.claims(dict(d,**{key:value})))
