import random
import shutil

import pytest

from calibration.hermes_desk.p055 import protocol as p, score


def rows(f):
    return [(c,f(c),1) for c in p.panel()]


def test_frozen_panel():
    cs = list(p.panel())
    assert len(set(cs)) == len(cs) == p.CALLS == 2028
    assert len(set(p.prompt(c) for c in cs)) == 338
    assert p.digest() == "537627f93f4edae802c0b64805a6e537d37c2000759a8c873a0c4e9437196550"
    for a in range(7):
        for d in range(3):
            cs1 = [c for c in cs if c.arm == a and c.depth == d]
            assert len(cs1) == 96 and sum(map(p.gold,cs1)) == 48


def test_dictionary_changes_only():
    for c in p.panel():
        if c.arm != 3:
            continue
        cases = [c._replace(arm=a) for a in (3,4,5,6)]
        prompts = [p.prompt(u).splitlines() for u in cases]
        assert len({tuple(x[:1]+x[2:]) for x in prompts}) == 1
        for i in (0,1):
            clauses = [line[1][:-1].split(". ") for line in prompts]
            assert clauses[i] == clauses[i+2][::-1]
        x,y,z,w = map(p.gold,cases)
        assert x == z != y == w


def test_truth_from_text():
    for c in p.panel():
        if c.arm == 7:
            continue
        lines = p.prompt(c).splitlines()
        noun,base,ordinary,_ = p.OBJECTS[c.obj]
        vocab = dict(zip(ordinary,base)) if c.arm == 1 else {}
        if len(lines) == 5:
            vocab = dict(clause.split(" means ") for clause in lines[1][:-1].split(". "))
        term = lines[-1].split()[-1][:-1]
        applies = lines[-3].endswith(" "+vocab.get(term,term)+".")
        assert lines[-1].count(" not ") == c.depth
        assert p.gold(c) == (applies != (c.depth == 1))


def test_oracle_and_shifted_reader():
    d,_ = score.pool(rows(p.gold))
    assert score.verdict(d) == "supports"
    assert all(x["qualified"] == 24 for x in d["joint"].values())
    assert all(x["complete"] == 24 for x in d["arms"].values())
    bad,_ = score.pool(rows(lambda c: p.gold(c) ^ int(3 <= c.arm <= 6)))
    assert bad["joint"]["plain"]["equivariant"] == 96
    assert bad["joint"]["plain"]["all_maps"] == 0
    assert score.verdict(bad) == "refutes"


def test_ignore_negation_and_dictionary():
    d,_ = score.pool(rows(lambda c: int(c.state == c.word)))
    assert d["arms"]["literal"]["ends"] == 96
    assert d["arms"]["literal"]["cycles"] == 0
    assert d["joint"]["plain"]["map_stable"] == 192
    assert d["joint"]["plain"]["all_maps"] == 0
    assert score.verdict(d) == "refutes"


def test_join_before_pooling():
    for split in (lambda c:c.seat%2,lambda c:c.obj%2):
        def mixed(c):
            return p.gold(c) if split(c) == (c.arm == 0) else 2
        d,_ = score.pool(rows(mixed))
        assert d["arms"]["literal"]["by_depth"]["plain"]["tables"] == 12
        assert d["joint"]["plain"]["all_maps"] == 12
        assert d["joint"]["plain"]["qualified"] == 0


@pytest.mark.parametrize("value", [0,1,2])
def test_constant(value):
    d,_ = score.pool(rows(lambda c:value))
    assert score.verdict(d) == "inconclusive"
    for a in d["arms"].values():
        assert a["constant"] == (96 if value < 2 else 0)
        assert a["cycles"] == 0
        assert all(row["tables"] == 0 for row in a["by_depth"].values())


def test_reject_corruption():
    r = rows(p.gold)
    for bad in (r[:-1],r+r[-1:],r[:1]+r[:-1],rows(lambda c: True),rows(lambda c: -1)):
        with pytest.raises(ValueError):
            score.pool(bad)
    assert p.parse("No","length") == p.parse("Yes!","stop") == p.parse(None,"stop") == 2


@pytest.mark.skipif(not shutil.which("lean"),reason="dedicated Lean workflow")
def test_lean_agrees():
    rng = random.Random(5755)
    for f in (p.gold,lambda c:rng.randrange(3)):
        assert len(score.vector(score.release(rows(f)))) == 184


def test_replay_on_mixed_panels():
    from calibration.hermes_desk.p055 import replay
    rng = random.Random(155)
    for invalid in (False,True):
        for noise in (0,0.005,0.1,0.5,1):
            def reader(c):
                return rng.randrange(2+invalid) if rng.random() < noise else p.gold(c)
            d,_ = score.pool(rows(reader))
            list(replay.claims(d))


def test_reject_fabricated_summary():
    import copy
    from calibration.hermes_desk.p055 import replay
    d,_ = score.pool(rows(p.gold))
    for key,value in [("map_stable",1),("order_stable",190),("qualified",23),("equivariant",95)]:
        bad = copy.deepcopy(d)
        bad["joint"]["plain"][key] = value
        with pytest.raises(ValueError):
            list(replay.claims(bad))
    d["arms"]["familiar"]["constant"] = 96
    with pytest.raises(ValueError):
        list(replay.claims(d))


def test_intact_endpoints_are_insufficient():
    d,_ = score.pool(rows(lambda c:p.gold(c._replace(depth=0))))
    assert d["joint"]["plain"]["qualified"] == 24
    for arm in d["arms"].values():
        assert arm["constant"] == arm["ends"] == 96
        assert arm["complete"] == arm["cycles"] == 0


def test_swaps_require_both_direction_and_truth():
    from calibration.hermes_desk.p055 import replay
    for f,expected in [(p.gold,(0,192,0)), (lambda c:1-p.gold(c),(0,0,192)),
                       (lambda c:0,(192,0,0)),(lambda c:2,None)]:
        d,_ = score.pool(rows(f))
        for depth in p.DEPTHS:
            assert replay.switches(d,depth) == expected
    rng = random.Random(742)
    r = rows(lambda c: rng.randrange(2))
    d,_ = score.pool(r)
    predictions = {c:x for c,x,_ in r}
    for k,depth in enumerate(p.DEPTHS):
        same,right,wrong = replay.switches(d,depth)
        pairs = [(x==p.gold(c),predictions[c._replace(arm=c.arm+1)]!=p.gold(c))
                 for c,x,_ in r if c.depth==k and c.arm in (3,5)]
        assert right == pairs.count((True,True))
        assert wrong == pairs.count((False,False))
        assert same == sum(a != b for a,b in pairs)


def test_release_and_saturation():
    import json
    from calibration.hermes_desk.p055 import replay
    d = json.loads((score.HERE/"pooled.json").read_text())
    assert sum("theorem constantArm" in x for x in replay.claims(d)) == 4
    assert score.verdict(d) == "refutes"
    assert d["arms"]["literal"]["by_depth"]["plain"]["tables"] == 6
    assert d["joint"]["plain"]["qualified"] == 0
    assert replay.switches(d,"plain") == (180,7,5)
    assert d["joint"]["plain"]["order_stable"] == 148
    assert d["joint"]["not"]["order_stable"] == d["joint"]["not"]["map_stable"] == 192
    assert all(d["arms"][k]["by_depth"]["not"]["yes"] == 32 for k in p.ARMS[3:])
    # Enumerate both balanced orientations of all 16 possible response tables.
    from itertools import product
    for key in ((1,0,0,1),(0,1,1,0)):
        for row in product(range(2), repeat=4):
            hits = [x == y for x,y in zip(key,row)]
            if any(hits[i] and hits[j] for i,j in ((0,1),(2,3),(0,2),(1,3))):
                continue
            assert sum(hits) <= 2
            assert sum(hits) < 2 or len(set(row)) == 1
