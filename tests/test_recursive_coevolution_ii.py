"""Controls for changing standards and independent recovery."""

import json
from itertools import product
from pathlib import Path

from research.recursive_coevolution_ii import audit


def test_all_tables_and_saved_report():
    data = audit.report()
    assert json.loads(Path(audit.__file__).with_name("report.json").read_text()) == data
    c = data["tables"]
    assert c["tables"] == 3**6 and c["decoder_mismatches"] == 0
    assert c["strict_gap"] == 48
    assert c["combined"] == 2 and c["ordered_pairs_combined"] == 4
    assert c["influence_everywhere"] == 6**3
    assert c["always_changes"] == 2**6 and c["invertible_columns"] == 6**2


def test_when_the_record_can_be_written_matters():
    assert audit.structural(audit.CYCLE) == (3, 2)
    assert audit.structural((0, 0, 1, 1, 2, 2)) == (1, 1)
    assert audit.structural((0,) * 6) == (3, 3)
    # Joint inversion by swapping back fails if the other side disappears.
    swapped = {(b, a) for a, b in product(range(3), repeat=2)}
    assert len(swapped) == 9
    assert {a for b, a in swapped if b == 0} == {0, 1, 2}


def test_approval_is_not_retroactive():
    # Same projected final state and endorsement, opposite prior verdicts.
    assert audit.turn(0, 1) == audit.turn(2, 0) == 1
    assert audit.apply((0, 0), (1, 1), (0, 0), (1, 1)) == (0, 0)
    assert audit.apply((2, 2), (0, 0), (0, 0), (1, 1)) == (1, 1)
    # An approved change can also make a repeat inadmissible.
    assert audit.apply((0, 0), (1, 1), (1, 1), (1, 1)) == (1, 1)
    assert audit.apply((1, 1), (1, 1), (1, 1), (1, 1)) == (1, 1)


def test_refusal_and_restore_are_independent():
    data = audit.bilateral()
    assert data["profiles"] == 1296 and data["accepted"] == 144
    assert data["post_only"] == data["pre_only"] == 108
    assert data["exit_choices"] == 576
    assert all(v == 0 for k, v in data.items() if k.endswith("_errors"))
    for votes in [(0, 0), (0, 1), (1, 0)]:
        assert audit.apply((0, 2), (0, 1), (1, 1), votes) == (0, 2)


def test_every_checkpoint_needs_more_than_the_origin():
    for n in range(11):
        h = audit.histories(n)
        assert h["history_sizes"] == [2**n] * 3
        assert h["origin_sizes"] == [min(n + 1, 3)] * 3
        assert h["replay_errors"] == 0
    # Even both endpoints together cannot reconstruct the middle.
    assert audit.turn(audit.turn(0, 1), 0) == audit.turn(audit.turn(0, 0), 1) == 0
    assert audit.turn(0, 1) != audit.turn(0, 0)
