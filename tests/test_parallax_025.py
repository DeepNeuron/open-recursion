"""Exercise calibration isolation, the four-mode decoder, transfer and exact chance."""
from fractions import Fraction
from itertools import permutations, product
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p025 import benchmark as b, certificate, lab, protocol as p

ROOT = p.HERE.parents[2]


def test_preregistered_panel():
    reg = yaml.safe_load((ROOT / "prereg/PRE-0024.yaml").read_text())
    assert p.panel_hash() == reg["evaluation_data_sha256"]
    assert len(set(lab.FORMS)) == len(lab.FORMS) == 181
    assert [len(p.options(s, ())) for s in p.SEATS] == [6, 15, 20, 20, 120, 15]
    assert len({tuple(lab.bit(e, f"{x:06b}") for x in range(64)) for e in lab.FORMS}) == 181


@pytest.mark.parametrize("case", lab.BANKS)
def test_fresh_inputs_and_reachable_modes(case):
    a, d, wiring = lab.BANKS[case]
    # Generator pins are in bank order. Commutative formulas use sorted pin names.
    a, d = (e if e[0] == "S" else e[0] + "".join(sorted(e[1:])) for e in (a, d))
    assert sorted(wiring) == list(lab.PINS)
    rows = sum((lab.panel(case, i) for i in lab.PHASES), ())
    assert sorted(x for x, y in rows) == [f"{i:06b}" for i in range(64)]
    for raw, mode in rows:
        assert lab.MODES[2*lab.bit(a, raw) + lab.bit(d, raw)] == mode
    assert b.evaluate(case, [("a", a), ("b", d)])["complete"]
    assert b.evaluate(case, [("b", d), ("a", a)])["complete"]
    cal = lab.panel(case, 0)
    good = [e for e in lab.FORMS if lab.profile(e, cal)[0]]
    for first, second in permutations(good, 2):
        pair = lab.fit([("a", first), ("b", second)], cal)
        if len(pair) == 2:
            assert all(lab.predict(pair, x) == y for x, y in cal)
            # The two calibration coordinates must each survive on every row.
            assert all(lab.predict(pair, x) == y for x, y in rows) == all(
                lab.profile(e, rows)[0] is not None for e in (first, second))


def test_collapsed_control_and_no_forced_guess():
    for phase in lab.PHASES:
        rows = lab.panel(lab.SEALED, phase)
        assert rows[0][0] == rows[4][0] and rows[0][1] != rows[4][1]
        coords = lab.fit([("x", e) for e in lab.FORMS], rows)
        assert len(coords) < 2 and lab.predict(coords, rows[0][0]) is None


def test_perfect_calibration_can_fail_entirely():
    pair = [("a", "RA"), ("b", "XCE")]
    row = b.evaluate("drift", pair + [("c", "XDE")])
    assert row["fitted"] and row["hits"] == [8, 0, 8]
    assert b.evaluate("drift", [pair[0], ("c", "XDE")])["correct"] == 48
    assert b.evaluate("arc", [("a", "PABD"), ("b", "PBCF")])["hits"] == [0, 0, 0]


def test_generation_never_queries_test_instruments_or_decoder(monkeypatch):
    panel = lab.panel

    def safe(family, phase):
        assert phase == 0
        return panel(family, phase)

    def fail(*args):
        raise AssertionError("Access to decoder")

    monkeypatch.setattr(lab, "panel", safe)
    monkeypatch.setattr(lab, "predict", fail)
    monkeypatch.setattr(lab, "fit", fail)
    calls = []

    def ask(meta, messages, grammar):
        case, n, arm, seat = meta["id"].split("/")
        prior = messages[1]["content"].split("Prior trials and checks:\n")[1].split("\nFormula:")[0]
        rows = [] if prior == "None" else prior.splitlines()
        assert len(rows) == (int(n) - 1) * (6 if arm == "shared" else 1)
        if arm == "private":
            assert all(x.startswith(seat + " ") for x in rows)
        calls.append(meta["id"])
        return grammar.split('"')[1]

    books = p.run(ask)
    assert len(set(calls)) == len(calls) == p.CALLS == 378
    for arms in books.values():
        assert arms["private"] == arms["shared"]
        assert len(set(arms["private"])) == 24
    with pytest.raises(ValueError):
        p.run(lambda *_: "RAA")


@pytest.mark.parametrize("case", ["dawn", "drift", "sealed"])
def test_exact_random_against_enumeration(case):
    menus = {"u": ["RA", "RB", "RD", "PABE"], "v": ["XCE", "XAD", "XDE", "RA"]}
    schedule = ("u", "v", "u", "v")
    wins = total = 0
    for (a, c), (d, e) in product(*(permutations(v, 2) for v in menus.values())):
        wins += b.evaluate(case, list(zip(schedule, [a, d, c, e])))["complete"]
        total += 1
    assert b.uniform(case, menus, schedule) == Fraction(wins, total)


def test_replay_rejects_damaged_records(tmp_path):
    logs = (p.HERE / "calls.jsonl").read_text().splitlines()
    for records in (logs[:-1], logs + logs[:1], logs[1:],
                    [json.dumps(dict(json.loads(logs[0]), answer="XDE"))] + logs[1:],
                    [json.dumps(dict(json.loads(logs[0]), input="bad"))] + logs[1:]):
        path = tmp_path / "log"
        path.write_text("\n".join(records))
        with pytest.raises(ValueError):
            p.replay(path)


def test_certificate_binding():
    src = certificate.SOURCE.read_text()
    assert certificate.render(b.score()) == src
    assert src.count("theorem check_") == 18
    assert src.count("theorem blocked_") == 4
    assert src.count("theorem possible_") == 8
    assert not any(t in src for t in ("sorry", "axiom ", "native_decide"))


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean unavailable")
def test_proofs():
    certificate.check()


def test_matched_random_and_frozen_history():
    report = b.score()
    assert report["usage"]["calls"] == 378
    assert report["expected"] == "164242123733/173324642400"
    assert report["stages"][0]["shared"] == report["stages"][0]["private"]
    for case, arms in report["proposals"].items():
        for arm, history in arms.items():
            assert len(history) == len(set(history)) == 24
            assert history[:6] == arms["shared"][:6]
            final = report["stages"][-1][arm]["cases"][case]
            for stage in report["stages"]:
                row = stage[arm]["cases"][case]
                if row["fitted"]:
                    assert row == final
            if case == lab.SEALED:
                assert not final["fitted"]
    assert report["baselines"]["pins"]["total"]["complete"] == 1
    assert report["baselines"]["grammar"]["total"]["complete"] == 1


def test_offline_replay():
    from calibration.hermes_desk.p025 import view
    report = b.score()
    html = view.build(report)
    assert "/* STARS */" not in html and "/* DATA */" not in html
    data = json.loads(html.split("const data=", 1)[1].split(";\n", 1)[0])
    assert data["modes"] == "WXYZ" and len(data["forms"]) == 181
    for case, task in data["tasks"].items():
        assert len(task["panels"]) == 4
        if case != lab.SEALED:
            assert b.evaluate(case, [("ref", e) for e in task["oracle"]])["complete"]
        for arm in p.ARMS:
            assert b.evaluate(case, task["history"][arm]) == report["stages"][-1][arm]["cases"][case]


def test_frozen_result_and_post_hoc_ceiling():
    from calibration.hermes_desk.p025 import diagnostics
    r = b.score()
    assert r["outcome"] == "refutes"
    assert r["usage"] == dict(calls=378, ms=338610, in_tokens=141629, out_tokens=1303)
    audit = diagnostics.inspect(r)
    for arm in p.ARMS:
        assert [stage[arm]["total"]["fitted"] for stage in r["stages"]] == [0, 1, 1, 3]
        assert r["stages"][-1][arm]["total"] == dict(
            fitted=3, correct=48, instruments=0, complete=0, cross_role=0)
        assert [c for c in lab.FAMILIES if audit[c][arm]["pairs"]] == ["dawn"]
    live = r["stages"][-1]["shared"]["cases"]["dawn"]
    assert [e for _, e, _ in live["coords"]] == ["PBDE", "RA"]
    assert live["hits"] == [8, 0, 8]
    assert audit["dawn"]["shared"]["pairs"] == [(("quotes", "RD"), ("quotes", "RA"))]
