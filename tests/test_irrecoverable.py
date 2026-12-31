import json
from dataclasses import replace
from pathlib import Path

import pytest

from research.parallax.irrecoverable import audit, decision, fork


def winners(receipt):
    return [f.lineage for f in receipt.findings if f.scope != "unknown"]


@pytest.mark.parametrize("epochs", [(3, 8), (8, 3), (5, 5)])
def test_eshaan_fork(epochs):
    sides = fork.fork(*epochs)
    assert sides[0].saved == sides[1].saved
    assert sides[0].head == sides[1].head
    first = fork.assess(sides, "r0")
    assert first.required_source == fork.SOURCE and not winners(first)
    assert first.evidence_state == "availability unknown"
    closed = fork.assess(sides, "r0", closed=True)
    assert "unrecoverable" in closed.evidence_state and not winners(closed)
    for side in sides:
        read = fork.selection(side, "r1")
        assert winners(fork.assess(sides, "r1", [read])) == [side.lineage]
        assert winners(fork.assess(reversed(sides), "r1", [read, read])) == [side.lineage]
        assert not winners(fork.assess(sides, "r2", [read]))
        assert not winners(fork.assess(sides, "r1", [read], closed=True))
    assert not winners(first)
    assert fork.replay()["local_simulations"] == {
        k: dict(status="COMPLETED", searches=3) for k in "AB"
    }


def test_fail_closed_and_no_independent_authority_assumption():
    a, b = fork.fork()
    reads = [fork.selection(side, "r") for side in (a, b)]
    # Two separate local yes answers break exclusivity. Check one shared view.
    assert [winners(fork.assess([a, b], "r", [r])) for r in reads] == [["A"], ["B"]]
    for order in (reads, reads[::-1]):
        receipt = fork.assess([a, b], "r", order)
        assert not winners(receipt) and receipt.evidence_state == "conflicting reads"
    assert not winners(fork.assess([a, a], "r", reads[:1]))
    mixed = replace(a, saved=replace(a.saved, earlier=b.saved.latest))
    assert not winners(fork.assess([mixed, b], "r", reads[:1]))
    assert not winners(fork.assess([a, b], "r", [replace(reads[0], source="")]))
    assert not winners(fork.assess([a, b], "r", [replace(reads[0], head=replace(a.head, revision=8))]))
    with pytest.raises(ValueError):
        fork.assess([a, b], "")


def test_ledger_preserves_costs_and_grants_nothing():
    late = ("A late", "B late")
    record = decision.ledger(late)
    assert (record["scope"], record["decision"]) == ("UNRESOLVED", "NO CLEAN OUTCOME")
    assert record["alternatives"]["wait"]["possible_in"] == list(late)
    assert decision.ledger(late, handoff=True)["clean"] == ["safe handoff"]
    assert decision.ledger(("A early", "B early"))["clean"] == ["wait"]
    assert not decision.ledger(("A late",))["permission_granted"]
    assert not record["permission_granted"] and record["clean"] == []
    with pytest.raises(ValueError):
        decision.ledger(())


def test_pairwise_is_insufficient():
    x, y, z = decision.ACTIONS
    menus = [{x, y}, {y, z}, {x, z}, {x, y, z}]
    assert all(a & b for a in menus for b in menus)
    assert decision.category(menus, [(0, 1, 2, 3)]) == "ambiguity remains"
    assert decision.category(menus, [(0, 1), (2, 3)]) == "clean after observation"


def test_registered_census():
    data = audit.report()
    assert data["grid"] == {"selected": 6, "rejected": 570}
    assert sum(data["census"]["cases"].values()) == 61_440
    assert all(data["census"]["observation_cells"].values())
    assert json.loads(json.dumps(data)) == json.loads(
        Path(audit.__file__).with_name("report.json").read_text())
