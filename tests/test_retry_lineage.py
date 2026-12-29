"""Independent controls for split recovery. One skill, sequential latest-only retry."""
from dataclasses import replace
from itertools import product

import pytest

from playground.parallax.live.retry_lineage import Head, Part, Split, check_lineage, restore
from playground.parallax.live.retry_restart import Checkpoint
from playground.parallax.live.retry_scope import COMPLETED, FAILED, PARTIAL, Outcome


def test_examples(capsys):
    check_lineage()
    rows = capsys.readouterr().out.splitlines()
    assert len(rows) == 5
    assert all("candidate scope unknown" in row for row in rows)
    assert sum("searches 3 each" in row for row in rows) == 4


def test_field_swap_matrix_against_explicit_application_list():
    # Hold credit fixed. Include identical bytes from a foreign task or old
    # revision, and wrong bytes carrying the right labels. Vary both reads.
    statuses = (COMPLETED, PARTIAL, FAILED)
    parts = [Part(t, r, o) for t, r, o in product(("A", "B"), (1, 2), statuses)]
    for first, last in product(statuses, repeat=2):
        state = Checkpoint(first, last)
        head = Head.commit("A", 2, state)
        for prefix, latest in product(parts, repeat=2):
            candidate = Split(prefix, latest)
            result = restore("A", candidate, head)
            if prefix != Part("A", 2, first) or latest != Part("A", 2, last):
                assert result is None
                continue
            assert result == state
            for retry in statuses:
                # Replace the last slot, derive status from the two slots directly.
                expected = first.status if first.status == retry.status else "PARTIAL"
                assert result.advance("retry", retry).total() == Outcome(expected, 3)


def test_zero_cost_repair_then_stale_read():
    # Use the application list as the oracle rather than Checkpoint.advance.
    applications = [PARTIAL]
    cached = applications[0]
    applications[0] = Outcome("COMPLETED", cached.searches)
    applications.append(FAILED)
    state = Checkpoint(*applications)
    stale = Split(Part("A", 1, cached), Part("A", 3, FAILED))
    head = Head.commit("A", 3, state)
    assert stale.unchecked().total() == state.total() == Outcome("PARTIAL", 2)
    assert stale.unchecked().advance("retry", COMPLETED).total() == Outcome("PARTIAL", 3)
    applications[-1] = Outcome("COMPLETED", applications[-1].searches + 1)
    assert all(app.status == "COMPLETED" for app in applications)
    assert sum(app.searches for app in applications) == 3
    assert restore("A", stale, head) is None
    assert restore("A", replace(stale, earlier=replace(stale.earlier, revision=3)), head) is None


def test_equal_versions_and_even_a_matching_old_head_do_not_prove_freshness():
    old = Checkpoint(COMPLETED, Outcome("FAILED", 0))
    current = old.advance("record", old.latest)
    pair = Split.capture("A", 2, old)
    assert pair.earlier.revision == pair.latest.revision
    assert restore("A", pair, Head.commit("A", 3, current)) is None
    # If the reference rolls back too, the observation is identical to a valid
    # restore before the third record. The checker cannot detect this.
    assert restore("A", pair, Head.commit("A", 2, old)) == old


def test_reference_and_both_parts_are_required_even_for_an_empty_prefix():
    state = Checkpoint(None, FAILED)
    pair = Split.capture("A", 1, state)
    head = Head.commit("A", 1, state)
    assert restore("A", pair, head) == state
    assert restore("A", pair, None) is None
    assert restore("A", None, head) is None
    with pytest.raises(ValueError):
        Head.commit(" ", 1, state)
    assert restore("B", pair, head) is None
    assert restore("A", pair, replace(head, task="B")) is None
    assert restore("A", pair, replace(head, revision=2)) is None
    assert restore("A", replace(pair, earlier=None), head) is None
    assert restore("A", replace(pair, latest=None), head) is None
    assert restore("A", replace(pair, latest=replace(pair.latest, value=None)), head) is None
    for bad in (None, True, 1.0, -1):
        with pytest.raises(ValueError):
            Head.commit("A", bad, state)
        assert restore("A", replace(pair, earlier=replace(pair.earlier, revision=bad)), head) is None


def test_order_and_metering_are_bound_even_when_status_or_total_matches():
    state = Checkpoint(COMPLETED, FAILED)
    head = Head.commit("A", 2, state)
    for other in (Checkpoint(FAILED, COMPLETED),
                  Checkpoint(Outcome("COMPLETED", 0), Outcome("FAILED", 2)),
                  Checkpoint(COMPLETED, Outcome("FAILED", 2))):
        assert restore("A", Split.capture("A", 2, other), head) is None
