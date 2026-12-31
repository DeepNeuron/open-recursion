"""Adversarial checks of the ANABASIS-006 design and raw-log replay."""
from hashlib import sha256
import json

import pytest

from research.anabasis006 import audit, design
from research.anabasis005 import experiment as old, infer

FROZEN = (design.HERE / "forecast.json").read_bytes()
OBSERVED = (design.HERE / "observed.txt").read_bytes()


def test_replay():
    assert sha256(OBSERVED).hexdigest() == "0f9f8cbd77da757f66aa4a9b3ad15f1fd2ecb478c3995bb9aa1840e49639fe0b"
    report = audit.score(FROZEN, OBSERVED.decode().splitlines())
    assert design.canonical(report) == (design.HERE / "report.json").read_text()
    assert len(report) == 6
    assert all(row == dict(words=79, bits=474, wrong_words=0, wrong_bits=0,
                           excluded_witnesses=79, integer_errors=0) for row in report.values())


def test_exchange_and_pooled_control():
    data = design.design()
    assert data["sizes"] == dict(none=81, left=80, right=80, joint=79)
    assert data["saved"]["left"] == ["BCAAAC"]
    assert data["saved"]["right"] == ["BAAAAC"]
    assert data["predictions"]["BAAABC"] == ["100010", "100011"]
    assert set(data["predictions"]) == {"B"+s+"C" for s in design.words(4)} - {"BCAAAC","BAAAAC"}


def test_removing_any_word_leaves_a_rival_even_with_feedback():
    # Independent simulator and 005 panel definitions. Along the reference
    # branch, every possible observation until the omitted query is identical.
    ref = design.archive()
    frozen = json.loads(FROZEN)["predictions"]
    words = [w for n in range(1, 7) for w in design.words(n)]
    truth = {w: infer.run(ref, w) for w in set(words) | set(old.PANEL)}
    found = {}
    for m in design.adversaries():
        if any(infer.run(m, w) != truth[w] for w in old.PANEL):
            continue
        w, = [w for w in words if infer.run(m, w) != truth[w]]
        assert w not in found
        found[w] = [truth[w], infer.run(m, w)]
    assert found == frozen
    assert sum(infer_pair[0] != infer_pair[1] for w, infer_pair in found.items()
               if w == "BAAABC") == 1


def test_six_states_escape():
    # One more state allows a fourth A before toggling the B transition.
    ref = design.archive()
    table = [[(0, 0), (1, 1), (0, 0)]] + [
        [(0, min(i+1, 5)), (1, int(i == 5)), (1, 0)] for i in range(1, 6)]
    for w in list(old.PANEL) + design.words(6):
        assert infer.run(ref, w) == infer.run(table, w)
    assert infer.run(ref, "BAAAABC") != infer.run(table, "BAAAABC")


def test_forged_last_bit_is_detected():
    rows = OBSERVED.decode().splitlines()
    rows[0] = rows[0][:-1] + "1"
    bad = audit.score(FROZEN, rows)["64/-60"]
    assert bad["wrong_bits"] == bad["integer_errors"] == 1
    assert bad["excluded_witnesses"] == 78


def test_malformed_measurements_and_forecast():
    rows = OBSERVED.decode().splitlines()
    for altered in (rows[:-1], rows + [rows[0]], rows[::-1]):
        with pytest.raises(ValueError):
            audit.score(FROZEN, altered)
    with pytest.raises(ValueError, match="forecast mismatch"):
        audit.score(FROZEN + b" ", rows)
