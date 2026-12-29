"""Source declarations, revision propagation and matched error diagnostics."""
import pytest

from playground.parallax.live.hermes_demo import seed
from playground.parallax.live.ledger import append, provision, snapshot


@pytest.fixture
def room(tmp_path):
    path = tmp_path / "room.sqlite3"
    tokens = {k: provision(path, k, "human" if k == "editor" else "ai") for k in ("editor", "a", "b", "c")}

    def write(author, kind, **fields):
        seen = snapshot(path, tokens[author])[1]["version"]
        body = dict(type=kind, seen=seen, text="example", **fields)
        return append(path, tokens[author], dict(request=str(seen), event=body))["id"]

    def add(name, target, **meta):
        return write(name, "evidence", source="record", target=target, lineage=meta)

    def view():
        return snapshot(path, tokens["editor"])[1]["independence"]

    write("editor", "challenge", role="Audit")
    return write, add, view


def test_fixture_transitive_roots_and_no_inferred_truth(tmp_path):
    path = tmp_path / "room.sqlite3"
    audit = snapshot(path, seed(path))[1]["independence"][0]
    assert audit["root_counts"] == {"north-07": 3, "south-12": 3}
    assert audit["effective_observers"] == 2
    assert audit["reports"][2]["via"] == [3]
    assert audit["reports"][2]["roots"] == ["north-07"]
    assert len(audit["pairs"]) == 15
    assert all(not roots for roots in audit["exclusive_roots"].values())


def test_distinct_sources_and_repeated_reports(room):
    write, add, view = room
    add("a", 1, roots=["one"], models=["common"], edges=["read/verify"])
    add("a", 1, roots=["one"])
    add("b", 1, roots=["two"], models=["common"], edges=["read/verify", "verify/file"])
    audit = view()[0]
    assert audit["observers"] == 2 and audit["effective_observers"] == 2
    assert audit["exclusive_roots"] == {"a": ["one"], "b": ["two"]}
    pair = audit["pairs"][0]
    assert pair["method_jaccard"] == .5 and pair["shared"]["models"] == ["common"]
    assert pair["matched_errors"]["phi"] is None
    add("c", 1, roots=["two"])
    assert view()[0]["effective_observers"] == pytest.approx(9/5)


def test_partial_overlap_and_unknown_ancestry(room):
    write, add, view = room
    a = add("a", 1, roots=["one", "two"])
    add("b", 1, via=[a], roots=["two", "three"])
    assert view()[0]["pairs"][0]["root_cosine"] == pytest.approx(2/6**.5)
    unknown = write("c", "evidence", target=1, source="unstructured")
    add("a", 1, via=[unknown], roots=["other"])
    report = view()[0]
    assert report["reports"][-1]["missing"] == [unknown]
    assert report["effective_observers"] is None and report["exclusive_roots"] is None
    assert report["pairs"][0]["method_jaccard"] is None


def test_revision_requires_explicit_rebinding(room):
    write, add, view = room
    a = add("a", 1, roots=["x"])
    b = add("b", 1, via=[a])
    c = add("c", 1, via=[b])
    assert view()[0]["effective_observers"] == 1

    def revise(author, target, **lineage):
        return write(author, "revision", target=target, source="amended", lineage=lineage)

    new = revise("a", a, roots=["y"])
    assert view()[0]["reports"][1]["stale"] == [a]
    assert view()[0]["effective_observers"] is None
    update = revise("b", b, via=[new])
    assert view()[0]["effective_observers"] is None
    revise("c", c, via=[update])
    assert view()[0]["root_counts"] == {"y": 3} and view()[0]["complete"]


def test_invalid_references_and_metadata(room):
    write, add, view = room
    a = add("a", 1, roots=["x"])
    other = write("editor", "challenge", role="Audit")
    foreign = add("a", other, roots=["x"])
    for invalid in (dict(roots="x"), dict(via=[True]), dict(via=[a, a]),
                    dict(roots=["x", "x"]), dict(roots=[" X "]), dict(via=[1]),
                    dict(via=[foreign]), dict(via=[9999]), dict(score=1)):
        with pytest.raises(ValueError):
            add("b", 1, **invalid)
    assert len(view()[0]["reports"]) == 1


def test_matched_error_history_by_role_with_corrections(room):
    write, add, view = room
    for i, role in enumerate(["Audit", "Audit", "Acquire", "Audit"]):
        target = write("editor", "challenge", role=role) if i else 1
        rows = [{"ref": add(name, target, roots=[name]), "pass": i == 0} for name in ("a", "b")]
        write("editor", "probe", target=target, outcomes=rows)
    matched = view()[0]["pairs"][0]["matched_errors"]
    assert matched["phi"] == 1 and matched["n"] == 3
    assert view()[2]["pairs"][0]["matched_errors"]["phi"] is None
    rows[1]["pass"] = True
    write("editor", "probe", target=target, outcomes=rows)
    revised = view()[0]["pairs"][0]["matched_errors"]
    assert revised["phi"] == pytest.approx(.5) and revised["n"] == 3
