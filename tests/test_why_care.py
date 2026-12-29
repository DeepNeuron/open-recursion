"""Regression tests retain the failed prediction as well as positive effects."""
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from research.parallax.why_care import census as model
from research.parallax.why_care.attacks import attacks
from research.parallax.why_care.patch import patch

HERE = Path(model.__file__).parent


def test_pre_registered_counts():
    rows = model.census()
    assert json.loads(json.dumps(rows)) == json.loads((HERE / "census.json").read_text())
    audit = attacks()
    assert json.loads(json.dumps(audit)) == json.loads((HERE / "attacks.json").read_text())
    for name, r in rows.items():
        s = r["modes"]
        n = s["archive"]["histories"]
        assert s["silent"]["counts"][3] == n
        for m in ("archive", "feedback"):
            h = s[m]["counts"]
            assert h == h[::-1] and h[0] > 0
        assert s["feedback"]["counts"][0] * 2 == n
        assert r["reversal"] is None  # registered prediction fails
        assert s["P"]["counts"] == s["E"]["counts"][::-1]
        assert Fraction(s["P"]["share"]) > Fraction(1, 2)
        for m in ("P", "E"):
            assert s[m]["share"] == audit[name][m+"_only"]
        assert sum(map(Fraction, audit[name]["path_length"])) == 1
        for mode in s.values():
            assert mode["survivor_share"] == "1"
            assert mode["undefined_runs"] == mode["counts"][0]
    assert model.summarize([1]+[0]*6)["survivor_share"] is None


def test_replay_observational_controls():
    for name, g in model.graphs().items():
        for delay, received in ((0, False), (2, True)):
            w = model.reversal(g, delay, received)
            outcomes = []
            for path in w["pair"]:
                row = [0]*6
                assert path["start"] in model.STARTS
                for t, (i, j) in enumerate(path["steps"]):
                    assert not row[i] and j in g[i]
                    b = 1 if i in path["start"] else -1
                    old = sum(row)
                    state = (t+1, i, b, j, row[j])
                    # Explicit fixed weights on augmented state.
                    vote = (old > 0)-(old < 0) if t >= delay else 0

                    def score(a):
                        return int(a == b) + 2*(a == row[j]) + 2*(a == vote)

                    margin = score(1)-score(-1)
                    assert margin != 0
                    row[i] = 1 if margin > 0 else -1
                assert state == w["observables"] and bool(state[-1]) == received
                assert old == path["balance"] and margin == path["margin"]
                outcomes.append(row[i])
            assert set(outcomes) == {-1, 1}, name


def test_every_chain_and_score():
    for n in range(1, 7):
        for path in product((-1, 1), repeat=n):
            for mode, expected in (("P", max(path)), ("E", min(path)),
                                   ("archive", path[0]), ("silent", path[-1])):
                msg = 0
                for b in path:
                    msg = 1 if model.margin(b, msg, 0, mode) > 0 else -1
                assert msg == expected
    for base, msg, bal in product((-1, 1), (-1, 0, 1), range(-5, 6)):
        vote = (bal > 0)-(bal < 0)
        gap = model.margin(base, msg, bal, "feedback")
        assert gap == base+2*msg+2*vote
        if vote and msg in (0, vote):
            assert gap*vote > 0


def test_patch_is_stable():
    g, xy = patch()
    assert patch(8) == (g, xy)
    assert g == ((1, 2, 5), (0, 3, 5), (0, 4), (1, 4), (2, 3), (0, 1))
    for i, tile in enumerate(xy):
        for j, other in enumerate(xy):
            assert (len(set(tile) & set(other)) == 2) == (j in g[i])
