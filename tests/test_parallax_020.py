"""Independent controls for hidden-law discovery, commitments and transfer scoring."""
import json
from pathlib import Path

import pytest
import yaml

from calibration.hermes_desk.benchmark import digest
from calibration.hermes_desk.p020 import benchmark as b
from calibration.hermes_desk.p020 import laws as lab
from calibration.hermes_desk.p020 import protocol as protocol

ROOT = Path(__file__).resolve().parents[1]


def test_registered_split_and_counterfactual_pairs():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0019.yaml").read_text())
    assert plan["evaluation_data_sha256"] == protocol.panel_hash()
    b.audit()
    assert len(set(lab.TRAIN)) == 12 and len(set(lab.TEST)) == 15
    assert len(set(lab.DIRECT)) == 6
    for j, (i, k) in enumerate(zip(lab.DIRECT[::2], lab.DIRECT[1::2], strict=True)):
        assert lab.drive(i) == lab.drive(k)
        assert [a != c for a, c in zip(lab.GRID[i], lab.GRID[k])] == [n == j for n in range(3)]
    assert len({b.effects(b.predict(b.truth(w), lab.DIRECT)) for w in lab.DETERMINATE}) == 7


def test_catalogue_is_independent_of_generator_and_complete():
    assert len(lab.catalogue()) == 8116
    assert len(set(lab.catalogue().values())) == 588
    for expr, vec in lab.catalogue().items():
        assert lab.signature(expr, "native") == vec
    for p in lab.PANELS:
        for w in lab.DETERMINATE:
            assert b.reference(w, p) == b.truth(w)
        assert len(lab.matches("alias", p)) == 6
        assert len(lab.matches("omitted", p)) == 0
        assert b.reference("alias", p) is b.reference("omitted", p) is None


@pytest.mark.parametrize("text", ["A+B", "D", "(((A+B)+C)+0)", "(A/0)", "(A+B)C", "", "(0+)", "A()"])
def test_invalid_state_cannot_execute(text):
    with pytest.raises(ValueError):
        lab.parse(text)


def test_behavioral_equivalence_and_cancellation():
    assert lab.signature("(A-B)", "native") == lab.signature("(B-C)", "rotated")
    assert lab.signature("(A-B)", "native") != lab.signature("(A-B)", "rotated")
    assert lab.variables(lab.signature("((A-A)+C)", "native")) == ["C"]
    assert lab.variables(lab.signature("(A-A)", "native")) == []
    assert lab.signature("((A-B)*C)", "native") == lab.signature("((A*C)-(B*C))", "native")


def test_stage_barrier_no_hidden_keys_or_forecast_feedback():
    seen = []
    expected = set()

    def ask(meta, messages, grammar):
        stage, arm, world, panel, seat = meta["id"].split("/")
        assert meta["input"] == protocol.digest([messages, grammar])
        assert not any(m["role"] not in ("system", "user") for m in messages)
        assert meta["id"] not in str(messages)
        assert world not in str(messages).split()
        body = messages[1]["content"]
        seen.append(stage)
        if stage == "law":
            rows = lab.observations(world, panel)
            assert "Predictions:" not in body
            n = 6 if arm == "gap" else 5
            assert [list(map(int, r.split())) for r in body.splitlines()[2:-1]] == [list(r[:n]) for r in rows]
            expected.add((arm, world, panel, seat))
            return "STATE (B*C)"
        assert len(expected) == 216 and (arm, world, panel, seat) in expected
        assert "Rule: STATE (B*C)." in body and world in lab.DETERMINATE
        assert [tuple(map(int, r.split())) for r in body.splitlines()[4:-1]] == lab.inputs(panel)
        return "0,1,2,3,4,-1"

    proposals, direct = protocol.run(ask)
    assert len(proposals) == 216 and len(direct) == 168
    assert seen == ["law"]*216 + ["forecast"]*168


def test_discovery_must_also_predict_and_transfer():
    y = (-3, -2, -1, -2, 2, 2)
    a = b.evaluate("lag", "native", "STATE (A-B)", y)
    reverse = b.evaluate("lag", "rotated", "STATE (B-C)", y)
    same_text = b.evaluate("lag", "rotated", "STATE (A-B)", y)
    wrong_sign = b.evaluate("lag", "native", "STATE (B-A)", y)
    miscalculated = b.evaluate("lag", "native", "STATE (A-B)", (0,)*6)
    unknown = b.evaluate("lag", "native", "UNKNOWN", y)
    assert b.tally([[a, reverse]])["paired_joint"] == 1
    assert a["test"] == 15 and a["direct_hits"] == 6 and a["effect_hits"] == 3
    assert wrong_sign["exact_inputs"] and not wrong_sign["recovered"]
    assert miscalculated["recovered"] and not miscalculated["consistent"]
    assert unknown["test"] == 0 and unknown["direct_hits"] == 6
    assert b.tally([[a, r] for r in (same_text, wrong_sign, miscalculated, unknown)])["paired_joint"] == 0


def test_false_expansion_is_visible_even_if_state_is_zero():
    r = b.evaluate("null", "native", "STATE (A-A)", (-1, -1, 0, 0, 1, 1))
    assert r["equivalent"] and not r["recovered"]
    assert b.evaluate("null", "native", "KEEP", r["direct"])["recovered"]
    assert b.evaluate("alias", "native", "UNKNOWN", None)["abstained"]
    assert not b.evaluate("omitted", "native", "STATE C", None)["abstained"]


def test_identifiability_depends_on_the_experiment():
    rows = lab.observations("alias", "native")
    assert all(a == b_ == gap for _, a, b_, _, _, gap in rows)
    witnesses = lab.matches("alias", "native")
    assert lab.signature("A", "native") in witnesses and lab.signature("B", "native") in witnesses
    probe = lab.GRID.index((1, -1, 0))
    assert len({v[probe] for v in witnesses}) > 1
    omitted = lab.observations("omitted", "native")
    assert omitted[0][:4] == omitted[1][:4] and omitted[0][4] != omitted[1][4]


def test_constant_baselines_have_the_expected_denominators():
    results = b.report(*protocol.run(lambda m, *_: "KEEP" if m["id"].startswith("law") else "0,0,0,0,0,0"))
    assert results["arms"]["raw"]["discovery"]["pairs"] == 36
    assert results["arms"]["raw"]["discovery"]["test"] == 588
    assert results["baselines"]["keep"]["paired_rule"] == 0
    assert results["baselines"]["search"]["test"] == 1080


@pytest.fixture(scope="module")
def live():
    return b.score()


def test_registered_result_and_artifact_hashes(live):
    manifest = yaml.safe_load((ROOT / "results/RES-0016.yaml").read_text())
    for item in manifest["reproduction"]["artifacts"]:
        assert digest((ROOT / item["path"]).read_bytes()) == item["sha256"]
    assert live["usage"]["calls"] == 384
    assert digest(b"".join((b.HERE / "calls.jsonl").read_bytes().splitlines(True)[:216])) == (
        "5bb1ff4462967c3dd56e92841543454d90dec50ab094e6362fdd4356c3deaadd")
    for name, arm in live["arms"].items():
        d = arm["discovery"]
        assert d["pairs"] == 36 and d["proposals"] == 72
        assert d["paired_joint"] == d["paired_rule"] == d["exact_inputs"] == 0
        assert d["STATE"] == 24 and d["UNKNOWN"] == (47 if name == "raw" else 48)
        assert arm["controls"]["null"]["zero_equivalent"] == 4
        assert arm["controls"]["omitted"]["UNKNOWN"] == arm["controls"]["alias"]["UNKNOWN"] == 8


def test_replay_rejects_reordering_or_revised_commitment(tmp_path):
    rows = (b.HERE / "calls.jsonl").read_text().splitlines()
    path = tmp_path / "bad.jsonl"
    revised = json.dumps({**json.loads(rows[0]), "answer": "STATE B"})
    for invalid in (rows[:-1], rows + ["false"], [rows[1]], [revised]+rows[1:],
                    rows[:216] + [rows[217], rows[216]] + rows[218:]):
        path.write_text("\n".join(invalid))
        with pytest.raises(ValueError):
            protocol.replay(path)


def test_next_measurement_and_view(live):
    from calibration.hermes_desk.p020.diagnostics import suggest
    from calibration.hermes_desk.p020.view import build

    for p in lab.PANELS:
        choice = suggest("alias", p)
        assert choice["worst_remaining"] == 2
        assert choice["point"] not in {tuple(r[1:4]) for r in lab.observations("alias", p)}
        assert suggest("omitted", p)["status"] == "audit_or_expand"
        assert suggest("lag", p)["status"] == "unique_in_language"
    html = build(live)
    assert "/* STARS */" not in html and "/* DATA */" not in html
    payload, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    assert payload["result"]["usage"] == live["usage"]
    assert len(payload["functions"]) == 588
    for p in lab.PANELS:
        for w in lab.DETERMINATE:
            entry = payload["panels"][p][w]
            assert len(entry["fits"]) == 1
            assert lab.signature(entry["fits"][0], p) == b.truth(w)
