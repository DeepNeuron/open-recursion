"""Negative controls and invariances for the finite intervention panel."""
import json
from pathlib import Path

from research.parallax.evidence_intervention import oracle as o


def test_counts_and_policy_symmetry():
    counts = json.loads(Path(o.__file__).with_name("counts.json").read_text())
    assert counts == o.summary()
    assert counts["roots"] == 2 * 16**4
    assert counts["safe"] == counts["original"] + counts["safe_dead_end"]
    assert counts["final"] - counts["final_only"] == counts["original"] - counts["original_only"]
    assert counts["safe_dead_end"] and counts["order_sensitive"] and counts["final_only"]


def test_answer_relabeling_does_not_move_the_boundary():
    for menu, left, right in o.grid():
        a, loss_a, b, loss_b = menu
        assert left == o.root((15 ^ a, loss_a), (15 ^ b, loss_b))
        assert left[0] == 1 - (loss_a & 1)
        assert right[0] == 1 - (loss_b & 1)
        for safe, original, final in (left, right):
            assert safe >= max(original, final)


def test_order_matters_even_without_losses():
    a, b = (1, 0), (2, 0)
    assert o.root(a, b) == (1, 1, 1)
    assert o.root(b, a) == (1, 0, 0)
    assert [o.simulate(a, b, p) for p in range(4)] == [
        (False, False), (True, True), None, None
    ]


def test_knowledge_by_degradation_and_reverse():
    assert o.root((1, 12), (0, 0)) == (1, 0, 1)
    assert o.root((1, 4), (2, 0)) == (1, 1, 0)


def test_post_effect_and_cumulative_cost():
    assert o.root((1, 1), (2, 0)) == (0, 0, 0)
    # B fits every world as a first question, yet its second-step
    # loss takes world 1 below the joint exposure requirement.
    assert o.root((2, 2), (1, 0))[0] == 1
    assert o.root((1, 0), (2, 2)) == (1, 0, 0)
