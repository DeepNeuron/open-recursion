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
