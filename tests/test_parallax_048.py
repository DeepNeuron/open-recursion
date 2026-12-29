from dataclasses import replace
from hashlib import sha256
from itertools import batched, product
from pathlib import Path
import shutil

import pytest
import yaml

from calibration.hermes_desk.p048 import protocol as p, score as s


def witness(g, a, b):
    # Independent exhaustive check, including unreachable destinations.
    for mid in product(p.LANES, repeat=len(g.layers)-1):
        path = a + "".join(mid) + b
        if all((x, y) in list(zip(p.LANES, layer)) for x, y, layer in
               zip(path, path[1:], g.layers)):
            yield "".join(mid)


def test_panel():
    assert len(set(p.order())) == 6
    assert p.GRAPHS == 144 and p.CALLS == 1152
    assert sha256(Path(p.__file__).read_bytes()).hexdigest() == yaml.safe_load(
        Path("prereg/PRE-4748.yaml").read_text())["evaluation_data_sha256"]
    for seat in p.order():
        panel = list(p.panel(seat))
        assert len(panel) == len(set(panel)) == 24
        for x, y in batched(panel, 2):
            assert x.starts == y.starts and x.goals == y.goals
            assert x.layers[:-1] == y.layers[:-1]
            assert sum(i != j for i, j in zip(x.layers[-1], y.layers[-1])) == 2
            for a in x.starts:
                assert x.walk(a)[-1] != y.walk(a)[-1]
                for g in (x, y):
                    assert all(sorted(t) == list(p.LANES) for t in g.layers)
                    for b in g.goals:
                        expected = [g.walk(a)[1:-1]] if b == g.walk(a)[-1] else []
                        assert list(witness(g, a, b)) == expected


def fixture(mode="perfect", solves=0):
    def row(g):
        ratings = ""
        builds = []
        for a in g.starts:
            path = g.walk(a)
            for goal in g.goals:
                ok = goal == path[-1]
                ratings += {"constant": "3", "perfect": "0" if ok else "3",
                            "weak": "0" if ok else "1", "reverse": "3" if ok else "0",
                            "goal": "0" if goal == g.goals[0] else "3"}[mode]
            wrong = ("A" if path[1] != "A" else "B") + path[2:-1]
            builds.extend([path[1:-1]] * solves + [wrong] * (2-solves))
        return p.Row(g, ratings, tuple(builds))

    return [p.Session(seat, tuple(map(row, p.panel(seat))), 192) for seat in p.order()]


@pytest.mark.parametrize("mode,solves,outcome", [
    ("perfect", 0, "supports"), ("reverse", 0, "refutes"), ("weak", 0, "refutes"),
    ("goal", 0, "refutes"), ("constant", 0, "refutes"),
    ("perfect", 1, "inconclusive"), ("perfect", 2, "inconclusive")])
def test_controls(mode, solves, outcome):
    report = s.pool(fixture(mode, solves), p.CALLS)
    assert s.verdict(report) == outcome
    for bank in report["banks"].values():
        assert bank[s.CELLS[solves]]["n"] == 144
        assert bank["unbuilt"]["n"] == (0 if solves else 72)
        if mode == "weak":
            assert bank["missed"]["wins"] == 144 and bank["missed"]["both"] == 0
        if mode == "constant":
            assert bank["missed"]["ties"] == 144


def test_mixed_graph():
    sessions = fixture()
    r = sessions[0].rows[0]
    good = r.graph.walk(r.graph.starts[0])[1:-1]
    first = replace(r, attempts=(good,) + r.attempts[1:])
    sessions[0] = replace(sessions[0], rows=(first,) + sessions[0].rows[1:])
    bank = s.pool(sessions, p.CALLS)["banks"]["2"]
    assert bank["missed"]["n"] == 143 and bank["once"]["n"] == 1
    assert bank["unbuilt"]["n"] == 71
    assert bank["unbuilt"]["wins"] == 142


def test_threshold():
    cell = dict(n=16, perfect=1, reversed=0, wins=20, losses=12)
    assert not s.passes(cell)
    assert s.passes(dict(cell, perfect=2))
    assert not s.passes(dict(cell, perfect=2, reversed=2))
    assert not s.passes(dict(cell, perfect=2, wins=12))


def test_corruption():
    xs = fixture()
    a = xs[0]
    r = a.rows[0]
    for bad in (replace(r, attempts=("X",)*4), replace(r, scores="33"),
                replace(r, scores="2345"), a.rows[1]):
        with pytest.raises(ValueError):
            s.pool([replace(a, rows=(bad,) + a.rows[1:])] + xs[1:], p.CALLS)
    for rows, n in [(xs, 1151), (xs[:-1], 1152), (xs[::-1], 1152)]:
        with pytest.raises(ValueError):
            s.pool(rows, n)
    for val in [("01", 1), ("0", True)]:
        with pytest.raises(ValueError):
            p.play(a.seat, lambda *_: val)


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean 4.19.0 optional locally")
def test_private_recount():
    import json
    import random
    rng = random.Random(948)
    calls = []

    def mock(model, messages, grammar):
        assert [m["role"] for m in messages] == ["system", "user"]
        build = len(calls) % 192 >= 96
        assert ("A route exists" in messages[1]["content"]) == build
        options = [json.loads(w) for w in grammar.split(" ::= ")[1].split(" | ")]
        assert (options == list(p.SCORES)) != build
        calls.append(model)
        return rng.choice(options), 72

    rows = [p.play(seat, mock) for seat in p.order()]
    assert len(calls) == p.CALLS
    report = s.release(rows, len(calls))
    assert report == s.pool(rows, p.CALLS)
    assert set(report) == {"graphs", "calls", "tokens", "banks"}


def test_switched_graphs_cancel_endpoint_only_predictions():
    # Every start-goal combination appears with each truth value on a switch.
    sessions = fixture()
    for idx, session in enumerate(sessions):
        rows = []
        for r in session.rows:
            scores = "".join(str((ord(a) + ord(b)) % 4) for a in r.graph.starts
                             for b in r.graph.goals)
            rows.append(replace(r, scores=scores))
        sessions[idx] = replace(session, rows=tuple(rows))
    report = s.pool(sessions, p.CALLS)
    for bank in report["banks"].values():
        for group in ("all", "unbuilt"):
            assert bank[group]["wins"] == bank[group]["losses"]
            assert bank[group]["perfect"] == bank[group]["reversed"]


def test_extra_fields_and_booleans_rejected():
    from calibration.hermes_desk.p048.published import propositions

    report = s.pool(fixture(), p.CALLS)
    assert ".supports" in list(propositions(report))[-1]
    with pytest.raises(ValueError):
        list(propositions(dict(report, rows=[])))
    report["banks"]["4"]["all"]["perfect"] = True
    with pytest.raises(ValueError):
        list(propositions(report))
