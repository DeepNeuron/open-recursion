import json
from pathlib import Path
import subprocess
import sys

from research.agpi_zero_011.traces import attacks, observations, reader, score

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_011"
DATA = json.loads((ROOT / "report.json").read_text())


def test_replay():
    for script, report in (("traces.py", "report.json"), ("independent.py", "followup.json")):
        output = subprocess.check_output([sys.executable, str(ROOT / script)])
        assert output == (ROOT / report).read_bytes()


def test_cost_flip_and_all_optima():
    for price, expected in ((4, (42, 0, True, 48)), (1, (24, 2, False, 24))):
        rows = [(r[f"cost_at_{price}"], r["bits"], r["inspect"], r["writers"])
                for r in DATA["modes"]]
        assert min(rows) == expected and sum(r[0] == expected[0] for r in rows) == 1
    codes = [tuple(map(int, w)) for w in DATA["conventions"]]
    assert len(set(codes)) == 48
    for w in codes:
        assert all(len(set(row)) == 4 for row in observations(w))
        assert score(w + reader(w)) == 42
    assert attacks(codes)["includes_blank"] == 24


def test_substitution_erasure_silent_damage():
    a = DATA["attacks"]
    assert a["rows"] == 576
    assert a["blank_hits"] == 144
    assert a["two_hidden_best_hits"] == 288
    assert a["replacement_follows_donor"] == 1728
    assert a["flip_hits"] == 0
    assert sum(a["cross_hits_per_12"].values()) == 48**2
    assert a["cross_hits_per_12"]["12"] == 48


def test_new_reader_ambiguity():
    for n, counts in DATA["transfer_by_candidate_count"].items():
        assert list(counts) == [str(4-int(n))]
    more = json.loads((ROOT / "followup.json").read_text())
    assert more["fresh"]["3"] == [2304, 2304, 1728, 576]
    assert more["fresh"]["2"] == [2592, 3456, 1728, 864]
    assert sum(more["cross_seed"].values()) == 26*25
    assert more["cross_seed"]["12"] == 10


def test_no_oracle_decoder_in_seed_scoring():
    for arm in DATA["arms"].values():
        assert len(arm["by_seed"]) == 32
        for digits, loss, errors in arm["by_seed"]:
            g = tuple(map(int, digits))
            assert score(g) == loss
            if errors == 0:
                assert g[4:] == reader(g[:4])
                assert loss == 42
    assert DATA["arms"]["selected"]["perfect"] == 26
    assert DATA["arms"]["neutral"]["perfect"] == 0
