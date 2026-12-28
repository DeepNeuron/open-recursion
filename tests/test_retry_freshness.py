"""Fresh at a read point versus consistent with a previously committed state."""
from dataclasses import replace
from itertools import product

import pytest

from playground.parallax.live.retry_freshness import (
    Comparison, assess_freshness, check_freshness, compare_at_read, separates,
)
from playground.parallax.live.retry_lineage import Head, Split, restore
from playground.parallax.live.retry_restart import Checkpoint
from playground.parallax.live.retry_scope import COMPLETED, FAILED, Outcome


def history():
    # Repeated zero-cost records can even leave both serialized fields unchanged.
    state = Checkpoint(None, COMPLETED)
    for revision in range(1, 6):
        yield Split.capture("A", revision, state), Head.commit("A", revision, state)
        state = state.advance("record", Outcome("FAILED", 0))


def test_all_rollbacks_and_prior_observations():
    # Oracle uses committed event positions alone, independent of the guard.
    commits = list(history())
    assert commits[2][1].digest == commits[4][1].digest
    for now, (_, current) in enumerate(commits):
        for index, (pair, candidate) in enumerate(commits[:now + 1]):
            assert restore("A", pair, candidate) is not None
            assert assess_freshness("A", pair, candidate, "read") == "unknown"
            answer = compare_at_read(candidate, "read", current)
            assert answer == Comparison(candidate, "read", index == now)
            for seen, (_, floor) in enumerate(commits[:now + 1]):
                expected = "not current" if index < seen else "unknown"
                assert assess_freshness("A", pair, candidate, "read", observed=floor) == expected
                assert assess_freshness("A", pair, candidate, "read", comparison=answer,
                                        observed=floor) == ("current" if index == now else "not current")


def test_bind_both_answers_to_read_and_exact_candidate():
    (_, old), (pair, head), (_, newer) = list(history())[:3]
    foreign = replace(head, task="B")
    other = Head.commit("A", head.revision, Checkpoint(None, FAILED))
    assert compare_at_read(head, "r", foreign) is None
    assert compare_at_read(head, "r", other) == Comparison(head, "r", False)
    for bit in (True, False):
        answer = Comparison(head, "r", bit)
        for wrong in (old, other, foreign):
            assert assess_freshness("A", pair, head, "r",
                                    comparison=replace(answer, candidate=wrong)) == "unknown"
        assert assess_freshness("A", pair, head, "next", comparison=answer) == "unknown"
        assert assess_freshness("A", pair, head, "", comparison=Comparison(head, "", bit)) == "unknown"
    for bit in (1, 0, None, "yes"):
        assert assess_freshness("A", pair, head, "r",
                                comparison=Comparison(head, "r", bit)) == "unknown"
    yes = compare_at_read(head, "r", head)
    # A foreign observation at the same revision could also be rejected as
    # a conflicting value. Move it off that revision to isolate task identity.
    foreign_later = replace(newer, task="B")
    assert assess_freshness("A", pair, head, "r", observed=foreign_later) == "unknown"
    for floor in (foreign, replace(old, task="B"), other, newer):
        assert assess_freshness("A", pair, head, "r", comparison=yes, observed=floor) == "unknown"
    mixed = replace(pair, latest=replace(pair.latest, value=FAILED))
    for saved, local in ((mixed, head), (None, head), (pair, None)):
        assert assess_freshness("A", saved, local, "r", comparison=yes) == "unknown"


def test_source_lag_and_read_id_reuse_can_each_hide_a_commit():
    _, (pair, old), (_, current) = list(history())[:3]
    first = compare_at_read(old, "one", old)
    assert assess_freshness("A", pair, old, "two", comparison=first) == "unknown"
    live = compare_at_read(old, "two", current)
    assert assess_freshness("A", pair, old, "two", comparison=live) == "not current"
    # Deliberate false positives outside the trust assumptions. Even a new
    # request to a lagging source gets the old answer with the new read ID.
    lagging = compare_at_read(old, "two", old)
    assert assess_freshness("A", pair, old, "two", comparison=lagging) == "current"
    assert assess_freshness("A", pair, old, "one", comparison=first) == "current"


def test_comparison_must_follow_commits_not_reservations():
    _, (pair, old), (_, proposed) = list(history())[:3]
    # In this schedule a writer reserved the next revision but never committed.
    # Comparing against the reservation incorrectly rules out the current pair.
    premature = compare_at_read(old, "read", proposed)
    actual = compare_at_read(old, "read", old)
    assert assess_freshness("A", pair, old, "read", comparison=premature) == "not current"
    assert assess_freshness("A", pair, old, "read", comparison=actual) == "current"


def test_reusable_labels_against_possible_worlds():
    # Group worlds by what the reader sees. A cell with both truth values
    # defeats every deterministic decoder, regardless of its implementation.
    for window in range(5):
        minimum = None
        for k in range(1, 6):
            for labels in product(range(k), repeat=5):
                outcomes = {}
                for now in range(5):
                    for candidate in range(now + 1):
                        if now - candidate <= window:
                            key = (candidate, labels[now])
                            outcomes.setdefault(key, set()).add(now == candidate)
                decodable = all(len(values) == 1 for values in outcomes.values())
                assert separates(labels, window) == decodable
                if decodable and minimum is None:
                    minimum = k
        assert minimum == window + 1


def test_sharp_boundary_and_parity_wrap():
    for window in range(10):
        labels = [i % (window + 1) for i in range(30)]
        assert separates(labels, window)
        assert not separates(labels, window + 1)
    assert not separates([0, 1, 0], 2)
    for bad in (-1, True, 1.5):
        with pytest.raises(ValueError):
            separates([0], bad)


def test_freshness_examples(capsys):
    check_freshness()
    rows = capsys.readouterr().out.splitlines()
    assert "both rolled back | unknown" in rows
    assert "replayed yes | unknown" in rows
    assert "live comparison | not current" in rows
    assert rows[-1].endswith("[1, 2, 3, 4, 5]")
