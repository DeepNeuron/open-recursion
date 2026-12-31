"""Identification, ambiguity, and independent failure witnesses."""
from itertools import permutations, product
import json

import pytest

from research.anabasis011 import archive, plan, reader, transfer


def test_commitments_and_exact_optima():
    assert transfer.frozen() == plan.freeze()
    for budget, adaptive, fixed in [(0, 2, 3), (1, 5, 9)]:
        frozen = transfer.frozen()[str(budget)]
        assert frozen["depth"] == adaptive and len(frozen["fixed"]) == fixed
        with pytest.raises(ValueError):
            plan.adaptive(plan.ROWS, budget, adaptive-1)
        with pytest.raises(ValueError):
            plan.fixed(plan.ROWS, budget, fixed-1)


def test_fixed_transcripts_separate_and_each_deletion_breaks_separation():
    def possible(qs):
        seen = set()
        for row in plan.ROWS:
            answers = tuple(row[q] for q in qs)
            variants = {answers[:j] + (1-answers[j],) + answers[j+1:] for j in range(len(qs))}
            variants.add(answers)
            if variants & seen:
                return False
            seen.update(variants)
        return True

    fixed = transfer.frozen()["1"]["fixed"]
    assert possible(fixed)
    for i in range(len(fixed)):
        assert not possible(fixed[:i]+fixed[i+1:])


def test_registered_panel_and_out_of_model_results():
    r = transfer.run()
    assert json.loads(json.dumps(r)) == json.loads((transfer.HERE/"report.json").read_bytes())
    assert not r["failures"]
    assert r["in_model"] == dict(placements_and_worlds=1728, trials=10368,
        identical_factual=1728, connected_ties=1728, ambiguous_duplicate=864,
        minimax_correct=10368, repeat_correct=10368, histories=41472,
        unanchored_four=10368, forced_wrong=31104)
    for method in ("minimax", "repeat"):
        assert r["two_flips"][method+"_wrong"] == r["two_flips"][method+"_trials"] == 1728
        assert max(map(int, r["lengths"][method])) == 5


def test_slots_are_equivariant_and_only_action_effects_matter():
    # A permutation outside the registered placement convention.
    order = (6, 2, 7, 0, 8, 5, 3, 1, 4)
    tree = transfer.frozen()["1"]["tree"]
    for loads, rank in product(permutations(range(3)), range(4)):
        deck, truth = archive.observe("001", loads, (1, 8), rank)
        shuffled = tuple(("ignored", deck[i][1]) for i in order)
        for continuous in (True, False):
            ask, log = archive.instrument(rank, loads, 1, {1})
            found = reader.attribute(shuffled, ask, lambda q: reader.follow(tree, q), continuous)
            assert {(order[i], order[j]) for i, j in found} == ({truth[rank]} if continuous else set(truth))
            if not continuous:
                assert not log


def test_aliases_do_not_trigger_arbitrary_choice():
    deck, _ = archive.observe("01", (1, 0, 2), (3, 6), 1, duplicate=True)
    with pytest.raises(ValueError, match="distinct"):
        reader.ordered(deck)
    duplicate = reader.effects(deck[3])[0][1:]
    assert len(reader.groups(deck)[duplicate]) == 4


def test_reject_modified_plan(monkeypatch, tmp_path):
    monkeypatch.setattr(transfer, "HERE", tmp_path)
    (tmp_path / "frozen.json").write_text("{}")
    with pytest.raises(ValueError, match="changed"):
        transfer.frozen()
