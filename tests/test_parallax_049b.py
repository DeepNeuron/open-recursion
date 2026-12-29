from hashlib import sha256
import random
from pathlib import Path
import shutil

import pytest
import yaml

from calibration.hermes_desk.p049b import protocol as p, score as s, collect as c


def good(t):
    if not t.depth:
        possible = t.index == 0
    else:
        gs = p.switches(t.seat)[p.DEPTHS.index(t.depth)]
        if t.arm == "trace":
            g = gs[t.index // 2]
            return g.walk(g.starts[t.index % 2])[1:]
        g = gs[t.index // 4]
        possible = g.walk(g.starts[t.index // 2 % 2])[-1] == g.goals[t.index % 2]
    if t.arm == "direct":
        return "Yes" if possible else "No"
    return "0" if possible == (t.arm == "original") else "3"


def fixture(solver=good):
    return [(t, solver(t), 90) for t in p.panel()]


def test_preregistration():
    doc = yaml.safe_load(Path("prereg/PRE-7749.yaml").read_text())
    assert sha256(Path(p.__file__).read_bytes()).hexdigest() == doc["evaluation_data_sha256"]
    assert doc["hypothesis"] == "H-7749"
    assert len(set(p.panel())) == len(list(p.panel())) == p.CALLS == 540
    assert len(set(p.SEATS)) == 6 and len(set(p.MODELS)) == 3


def test_switches():
    for seat in p.SEATS:
        for depth, (x, y) in zip(p.DEPTHS, p.switches(seat), strict=True):
            assert x.starts == y.starts and x.goals == y.goals
            assert x.layers[:-1] == y.layers[:-1] and len(x.layers) == depth
            assert sum(a != b for a, b in zip(x.layers[-1], y.layers[-1])) == 2
            for g in (x, y):
                assert all(sorted(layer) == list("ABCD") for layer in g.layers)
            for start in x.starts:
                assert x.walk(start)[-1] != y.walk(start)[-1]


def test_prompts():
    for t in p.panel():
        messages, grammar = p.request(t)
        assert [m["role"] for m in messages] == ["system", "user"]
        assert grammar.startswith("root ::= ")
        assert p.valid(t, good(t))
        if t.arm == "trace":
            assert "finish at" not in messages[1]["content"]
            assert grammar.count("[ABCD]") == t.depth
        if t.depth and t.arm == "original":
            g = p.switches(t.seat)[p.DEPTHS.index(t.depth)][t.index//4]
            assert messages == p.routes.messages(t.seat, g, g.starts[t.index//2%2],
                                                 g.goals[t.index%2])


def test_perfect_is_not_recovery():
    r, _ = s.score(fixture())
    assert s.verdict(r) == "refutes"
    for a in r["arms"].values():
        assert a["labels"] == 6
        for d in p.DEPTHS:
            assert list(a[str(d)].values()) == [24,24,24,0,24,6]
    assert all(list(z.values()) == [24,24,12,6] for z in r["traces"].values())


def test_constant_and_polarity():
    r, _ = s.score(fixture(lambda t: good(t) if t.arm == "trace"
                           else ("Yes" if t.arm == "direct" else "0")))
    assert r["arms"]["original"]["2"]["possible"] == 24
    assert r["arms"]["reverse"]["2"]["impossible"] == 24
    assert all(a["2"]["changed"] == a["2"]["perfect"] == 0 for a in r["arms"].values())
    assert s.verdict(r) == "refutes"


def test_same_role_required():
    def split(t):
        if t.arm == "trace":
            return good(t)
        if t.arm == "direct":
            if (t.seat in p.SEATS[:3]) == (t.depth == 2):
                return good(t)
            return "Yes"
        return "0"

    r, _ = s.score(fixture(split))
    assert r["arms"]["direct"]["1"]["perfect"] == r["arms"]["direct"]["2"]["perfect"] == 3
    assert s.verdict(r) == "refutes"


def test_false_trace():
    def solver(t):
        path = good(t)
        if t.arm == "trace" and t.depth > 1:
            return ("B" if path[0] == "A" else "A") + path[1:]
        return path

    r, _ = s.score(fixture(solver))
    for d in ("2", "4"):
        z = r["traces"][d]
        assert z["endpoint"] == 24 and z["valid"] == z["certified"] == 0


def test_reject_corruption():
    data = fixture()
    t, x, _ = data[0]
    for bad in (data[:-1], data[::-1], data + data[:1], [(t, "", 8)] + data[1:],
                [(t, x, True)] + data[1:]):
        with pytest.raises(ValueError):
            s.pack(bad)


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean 4.19.0 in the hosted workflow")
def test_private_recount(tmp_path, monkeypatch):
    from contextlib import nullcontext
    import json
    import subprocess

    rng = random.Random(7749)

    def mixed(t):
        if t.seat == p.SEATS[0]:
            return "0" if t.arm == "original" else good(t)
        if t.arm == "trace":
            return "".join(rng.choices("ABCD", k=t.depth))
        return rng.choice(("Yes", "No") if t.arm == "direct" else tuple("0123"))

    data = fixture(mixed)
    expected, _ = s.score(data)
    assert s.verdict(expected) == "supports"
    assert len(s.values(expected)) == 72
    it = iter(data)

    def respond(url, model, messages, grammar):
        t, answer, _ = next(it)
        assert (messages, grammar) == p.request(t)
        assert model == p.MODELS[p.SEATS.index(t.seat)]
        return dict(model=model, choices=[dict(finish_reason="stop", message=dict(content=answer))],
                    usage=dict(prompt_tokens=89, completion_tokens=1))

    monkeypatch.setattr(c, "request", respond)
    monkeypatch.setattr(c, "inference", lambda *args: nullcontext("mock"))
    # Diagnostics are safe on this synthetic test, never on actual inference.
    run = subprocess.run
    def visible(*args, **kwargs):
        kwargs.pop("stdout", None)
        kwargs.pop("stderr", None)
        return run(*args, **kwargs)
    monkeypatch.setattr(subprocess, "run", visible)
    c.collect(None, None, tmp_path)
    assert json.loads((tmp_path/"aggregate.json").read_text()) == expected
    assert set(expected) == {"calls", "tokens", "arms", "traces"}


def test_published_aggregates():
    import json
    from calibration.hermes_desk.p049b.replay import claims

    r = json.loads((s.HERE/"pooled.json").read_text())
    assert len(s.values(r)) == 72
    assert s.verdict(r) == yaml.safe_load(Path("results/RES-7749.yaml").read_text())["outcome"]
    assert list(claims(r))[-1].startswith("theorem observed")
    with pytest.raises(ValueError):
        list(claims(dict(r, rows=[])))
    r["arms"]["direct"]["labels"] = True
    with pytest.raises(ValueError):
        list(claims(r))
