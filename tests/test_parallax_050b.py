from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p050b import collect, protocol as p, score as s


def oracle(t):
    if t.block < 0:
        return p.CHOICES[t.task][t.item]
    error = p.block(t.seat, t.block)[t.item].first()
    return str(error) if t.task else ("No" if error else "Yes")


def fixture(solver=oracle):
    return [(t, solver(t), 77) for t in p.panel()]


def test_roster():
    assert len(set(p.panel())) == len(list(p.panel())) == p.CALLS == 762
    assert len(set(p.SEATS)) == 6 and len(set(p.MODELS)) == 3
    plan = yaml.safe_load(Path("prereg/PRE-7750.yaml").read_text())
    assert plan["evaluation_data_sha256"] == sha256(Path(p.__file__).read_bytes()).hexdigest()
    assert plan["hypothesis"] == "H-7750"


def test_all_crossings():
    for seat in p.SEATS:
        for n, (domain, kind, k) in enumerate(p.BLOCKS):
            a, b, c, d, e = p.block(seat, n)
            assert a.maps == b.maps and c.maps == d.maps and a.maps != c.maps
            assert a.path == c.path and b.path == d.path
            assert [i for i in range(5) if a.path[i] != b.path[i]] == [k]
            expected = (k,) if kind == "merge" else (k, k+1)
            assert [t.errors() for t in (a,b,c,d,e)] == [(),expected,expected,(),(4,)]
            for i, item in enumerate((a,b,c,d,e)):
                truth = p.follow(item.path[0], item.maps)
                assert (item.path[-1] == truth[-1]) == (i < 4)
                if domain == "counter":
                    for f in item.maps:
                        assert f in [p.shift(x) for x in (1, 2, 3)] + [p.MOD_TWO]


def test_prompts():
    for t in p.panel():
        msgs, grammar = p.request(t)
        assert [m["role"] for m in msgs] == ["system", "user"]
        assert grammar == ("root ::= " + " | ".join(map(json.dumps, p.CHOICES[t.task])))
        if t.block >= 0:
            assert "supplied" not in msgs[1]["content"]
            assert "Proposed path" in msgs[1]["content"]


def test_perfect():
    data, _ = s.score(fixture())
    assert set(data["roles"].values()) == {6}
    assert len(s.values(data)) == 187
    assert [row[k] for k, row in enumerate(data["confusion"])] == [144,48,48,48,72]
    assert all(c["paired"] == 12 and c["joint_four"] == 6 for c in data["blocks"])


@pytest.mark.parametrize("policy", ["endpoint", "path", "rules", "invert"])
def test_shortcuts(policy):
    def solve(t):
        if t.block < 0 or t.task:
            return oracle(t)
        x = p.block(t.seat, t.block)[t.item]
        yes = {"endpoint": p.follow(x.path[0], x.maps)[-1] == x.path[-1],
               "path": x.path[1] % 2 == 0, "rules": x.maps[0][0] < 2,
               "invert": bool(x.errors())}[policy]
        return "Yes" if yes else "No"

    data, _ = s.score(fixture(solve))
    assert data["roles"]["any_audit"] == data["roles"]["transfer"] == 0
    for cell in data["blocks"]:
        if policy == "endpoint":
            assert cell["rejected_bad"] == 0 and cell["rejected_end"] == 6
        elif policy == "invert":
            assert cell["inverted"] == 12
        else:
            assert cell["paired"] == cell["inverted"]


def test_transfer_stays_within_role_and_requires_every_axis():
    assert s.transfer([0,10])
    for other in (1, 4, 7, 9):
        assert not s.transfer([0, other])

    def split(t):
        if t.block == (0 if t.seat == p.SEATS[0] else 10):
            return oracle(t)
        return "Yes" if not t.task else "0"
    data, _ = s.score(fixture(split))
    assert data["roles"]["any_joint"] == 6 and data["roles"]["transfer"] == 0


def test_detection_without_location():
    data, _ = s.score(fixture(lambda t: "0" if t.task else oracle(t)))
    assert data["roles"]["any_audit"] == 6 and data["roles"]["any_joint"] == 0


def test_corruption():
    rows = fixture()
    t, x, n = rows[0]
    for bad in (rows[:-1], rows[::-1], rows + rows[:1], [(t, "5", n)] + rows[1:],
                [(t, x, True)] + rows[1:]):
        with pytest.raises(ValueError):
            s.score(bad)


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean 4.19.0 in dedicated CI")
def test_synthetic_collection_and_lean(monkeypatch, tmp_path):
    rng = random.Random(50)

    def mixed(t):
        if t.seat == p.SEATS[0] or (t.seat == p.SEATS[1] and t.block in (1, 9)):
            return oracle(t)
        return rng.choice(p.CHOICES[t.task])

    data = fixture(mixed)
    expected, _ = s.score(data)
    it = iter(data)

    def request(url, model, messages, grammar):
        t, x, _ = next(it)
        assert (messages, grammar) == p.request(t)
        assert model == p.MODELS[p.SEATS.index(t.seat)]
        return dict(model=model, choices=[dict(finish_reason="stop", message=dict(content=x))],
                    usage=dict(prompt_tokens=76, completion_tokens=1))

    monkeypatch.setattr(collect, "request", request)
    monkeypatch.setattr(collect, "inference", lambda *args: nullcontext("mock"))
    collect.collect(None, None, tmp_path)
    assert json.loads((tmp_path/"aggregate.json").read_text()) == expected
    assert set(expected) == {"calls", "tokens", "roles", "blocks", "confusion"}


def test_exhaustive_crossed_response_space():
    from itertools import product

    for k in p.POSITIONS:
        for bits in product((True, False), repeat=4):
            for loc in product(range(5), repeat=4):
                gold = [0, k, k, 0, 4]
                result = s.summarize(gold, [*bits, False], [*loc, 4])
                cell = dict(zip(s.FIELDS, result, strict=True))
                expected = bits == (True, False, False, True)
                assert cell["audit_four"] == expected
                assert cell["joint_four"] == (expected and loc == (0, k, k, 0))
                assert (cell["accepted_clean"] + cell["rejected_bad"] + cell["inverted"]
                        == 2 + cell["paired"])
                if cell["joint_four"]:
                    assert cell["changed_rules"] == 2


def test_public_schema():
    from calibration.hermes_desk.p050b.replay import claims

    data, _ = s.score(fixture())
    assert list(claims(data))[-1].endswith("true := by decide")
    with pytest.raises(ValueError):
        list(claims(dict(data, rows=[])))
    data["blocks"][0]["joint_bad"] = False
    with pytest.raises(ValueError):
        list(claims(data))
