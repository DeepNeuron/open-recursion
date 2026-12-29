import shutil
import random
import json
import pytest
from calibration.hermes_desk.p053 import protocol as p, score, sources


def rows(f):
    return [(c, f(c), 1) for c in p.panel()]


def oracle(c):
    return int(p.ITEMS[c.item][2]) ^ c.reverse


def test_frozen():
    cases = list(p.panel())
    assert len(set(cases)) == len(cases) == p.CALLS == 312
    assert p.digest() == "edebac76a0c9a7f0dda5c82095ab055ce6d2f7d3fa8b6db112f08c36af014c0d"
    for c in cases:
        prompt = p.payload(c)["messages"][1]["content"]
        assert "pivot" not in prompt and "_onto" not in prompt
    assert len(set(x[0] for x in p.ITEMS[:12])) == 12
    assert all(sources.body(i) in sources.unit() for i in range(4))


@pytest.mark.parametrize("s,stop,n", [("Yes\n","stop",1), ("No","stop",0),
    ("Yes.","stop",2), (None,"stop",2), ("No","length",2)])
def test_format(s, stop, n):
    assert p.parse(s, stop) == n


def test_controls():
    good = score.pool(rows(oracle))[0]
    assert list(good["totals"].values()) == [6]*4
    for v in (0, 1, 2):
        d = score.pool(rows(lambda c: v))[0]
        assert sum(x["correct"] for x in d["groups"].values()) == (156 if v < 2 else 0)
        assert all(x["both"] == 0 for x in d["groups"].values())
    # Read style as route. Pass only comparisons that differ on both.
    def style(c):
        return oracle(c) ^ int(c.item < 8)
    d = score.pool(rows(style))[0]
    assert [d["groups"][k]["both"] for k in p.GROUPS[:3]] == [0,0,24]
    assert d["totals"]["all_comparisons"] == 0


def test_keep_roles_separate():
    d = score.pool(rows(lambda c: oracle(c) ^ int((c.seat == 0) == (c.item < 24))))[0]
    assert d["totals"]["all_proof_items"] == 5
    assert d["groups"]["supplied"]["perfect_roles"] == 1
    assert d["totals"]["qualified"] == 0


def test_reject_incomplete_or_corrupt():
    r = rows(oracle)
    for bad in (r[1:],r+r[:1],r[:1]+r[:-1],rows(lambda c: True),rows(lambda c: 3)):
        with pytest.raises(ValueError):
            score.pool(bad)


@pytest.mark.skipif(not shutil.which("lean"), reason="dedicated Lean workflow")
def test_private_audit():
    rng = random.Random(5753)
    for f in (oracle, lambda c: rng.randrange(3)):
        assert len(score.vector(score.release(rows(f)))) == 46


def test_verdict_and_bounds():
    from calibration.hermes_desk.p053 import replay
    examples = [(oracle, "supports"), (lambda c: 1, "inconclusive"),
                (lambda c: oracle(c) if c.item >= 24 else 1, "refutes")]
    for f, expected in examples:
        d = score.pool(rows(f))[0]
        assert replay.decision(d) == expected
        assert len(list(replay.claims(d))) == 14
    rng = random.Random(57)
    for _ in range(64):
        d = score.pool(rows(lambda c: rng.randrange(3)))[0]
        list(replay.claims(d))


def test_reject_corrupt_release():
    from calibration.hermes_desk.p053 import replay
    d = score.pool(rows(oracle))[0]
    for key, value in (("valid", 49), ("both", 23), ("correct", 47),
                       ("flips", 0), ("perfect_roles", True), ("yes", 0)):
        bad = json.loads(json.dumps(d))
        bad["groups"]["same_route"][key] = value
        with pytest.raises(ValueError):
            list(replay.claims(bad))
    d["totals"]["qualified"] = 0
    with pytest.raises(ValueError):
        list(replay.claims(d))


def test_source_guide():
    import re
    guide = (score.HERE/"Reading.md").read_text()
    links = re.findall(r"\]\(([^()#]+\.lean)#L(\d+)(?:-L(\d+))?\)", guide)
    assert len(links) == 14
    for name, start, end in links:
        lines = (score.HERE / name).read_text().splitlines()
        assert 1 <= int(start) <= int(end or start) <= len(lines)


def test_published_margins():
    from calibration.hermes_desk.p053 import replay
    d = json.loads((score.HERE/"pooled.json").read_text())
    list(replay.claims(d))
    assert replay.decision(d) == "refutes"
    groups = [d["groups"][k] for k in p.GROUPS[:-1]]
    assert sum(g["valid"] for g in groups) == 288
    assert sum(g["yes"] for g in groups) == 229
    assert sum(g["correct"] for g in groups) == 143
    assert sum(g["flips"] for g in groups) == 25
    assert sum(g["both"] for g in groups) == 12
    assert sum(g["both"] for g in groups[1:3]) == 0
    assert sum(g["flips"] for g in groups[4:]) == 0
    assert d["groups"]["supplied"]["perfect_roles"] == 4
