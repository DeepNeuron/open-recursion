"""Against composition, hidden expansion and overconfident early stopping."""
from functools import lru_cache
import json
from pathlib import Path

import pytest

from research.anabasis015 import policy, verify


def test_frozen_panel_and_replay():
    assert policy.freeze() == verify.frozen()
    out = verify.run()
    assert json.loads(json.dumps(out)) == json.loads((policy.HERE/"report.json").read_bytes())
    c = out["counts"]
    assert (c["cases"], c["authorized"], c["early_yes"]) == (17792, 9496, 7392)
    assert c["yes_multiple_languages"] == 7212
    assert c["union_xor_exposed"] == c["archives"] == 278
    assert c["separate_false_yes"] == 1352 and c["empty_equal"] == 684


def test_independent_closure_matches_every_response():
    for w in verify.WORLDS:
        tag = verify.index(w)
        words = {sum(b << i for i, b in enumerate(f)) for f in verify.language(w)}
        assert words == policy.closure(tag & 7, tag >> 3)


def test_or_xor_synthesis_is_destructive_on_each_omission():
    joint = policy.closure(7, 3)
    assert joint == frozenset(range(0, 256, 2))
    for full, kept in verify.panel():
        original = sum(b << x for x, b in full)
        for x, _ in set(full) - set(kept):
            alternate = original ^ (1 << x)
            assert alternate in joint
            assert all((alternate >> i & 1) == b for i, b in kept)
            assert not all((alternate >> i & 1) == b for i, b in full)


def test_concrete_missing_distinction():
    # C explains all seven pulses. A, AB, C alone force C under
    # either single operation. C XOR (A AND C) slips past both audits.
    full = tuple((x, int(bool(x & 4))) for x in range(1, 8))
    kept = ((1, 0), (3, 0), (4, 1))
    assert (full, kept) in set(verify.panel())
    for t in (3, 7):
        assert {f for f in policy.closure(t, t)
                if all((f >> x & 1) == b for x, b in kept)} == {240}
    ac = policy.combine(3, policy.combine(7, 170, 240), policy.combine(3, 170, 240))
    assert ac == 170 & 240
    rival = policy.combine(3, 240, ac)
    assert rival in policy.closure(7, 3) and rival != 240
    assert all((rival >> x & 1) == b for x, b in kept)


def test_optimum_by_feasible_cost_pairs():
    # Rebuild the attainable cost frontier using lists of worlds,
    # without trusting the search's live bitsets or depth budget.
    for key, entry in verify.frozen()["policies"].items():
        good = {i for i in range(64) if int(key, 16) >> i & 1}

        @lru_cache(None)
        def costs(worlds):
            if len(good.intersection(worlds)) in (0, len(worlds)):
                return ((0, 0),)
            pairs = {}
            for q in range(6):
                a = tuple(w for w in worlds if w >> q & 1)
                b = tuple(w for w in worlds if not (w >> q & 1))
                if a and b:
                    for da, ca in costs(a):
                        for db, cb in costs(b):
                            d = 1 + max(da, db)
                            pairs[d] = min(pairs.get(d, 10000), ca+cb+len(worlds))
            return tuple(pairs.items())
        assert min(costs(tuple(range(64)))) == (entry["depth"], entry["total"]) == (6, 240)


def test_cost_for_unanimous_and_single_bit():
    assert policy.plan(0)["tree"] == "N"
    assert policy.plan(policy.ALL)["tree"] == "Y"
    assert policy.plan(policy.YES[2]) == dict(depth=1, total=64, tree="2NY")
    with pytest.raises(ValueError):
        policy.approved(1, 2)


def test_reject_modified_policy(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "HERE", Path(tmp_path))
    (tmp_path / "frozen.json").write_text("{}")
    with pytest.raises(ValueError, match="policy changed"):
        verify.frozen()
