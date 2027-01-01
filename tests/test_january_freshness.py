"""Presentation, retained evidence and cutoff checks for A2A #2670."""
from copy import deepcopy
from itertools import product
import json

import pytest

from research.parallax.irrecoverable.january import freshness as f, suite


def fixture(name):
    return next(case for key, case, _ in f.cases() if key == f"freshness/{name}/3-8")


def test_same_receipt_three_views_no_rewrite():
    views = [fixture(k) for k in ("standalone", "cached-conflict", "same-at-cut")]
    assert all(v["presentation"] == {"batches": ["AA"]} for v in views)
    before = deepcopy(views)
    out = [f.reference(v) for v in views]
    assert views == before
    assert [r["at_issue"] for r in out] == ["A"] * 3
    assert [r["current"] for r in out] == ["unestablished", "conflict", "A"]
    assert all(r["scope"] == {"A": "unknown", "B": "unknown"} for r in out[:2])
    assert out[2]["scope"] == {"A": "latest application", "B": "unknown"}
    assert all(r["as_of"] == "cut-2" and r["stream"] == f.STREAM for r in out)


def test_holder_cannot_supply_the_verifiers_head():
    case = fixture("same-at-cut")
    case["presentation"]["claimed_head"] = case["verifier"].pop("head")
    case["verifier"]["head"] = None
    assert case == fixture("holder-claims-latest")
    assert f.reference(case)["current"] == "unestablished"
    case["verifier"]["retained"] = ["AA", "B"]
    assert f.reference(case)["current"] == "conflict"


def test_continuations_against_distinct_lineage_oracle():
    # Reconstruct neither January grade nor its checkpoint test. Enumerate
    # possible worlds directly for each issued prefix and verifier view.
    for batches in product(("A", "B", "AA", "AB"), repeat=3):
        for i in range(1, 4):
            case = fixture("same-at-cut")
            case["presentation"]["batches"] = list(batches[:i])
            ctx = case["verifier"]
            head = ctx["head"]
            head["batches"] = list(batches)
            for k in range(4):
                ctx["retained"] = list(batches[:k])
                for closed in (False, True):
                    ctx["head"] = head if closed else None
                    visible = batches if closed else batches[:max(i, k)]
                    possibilities = {frozenset("".join(visible) + suffix)
                                     for suffix in ([""] if closed else ["", "A", "B"])}
                    if len(possibilities) > 1:
                        want = "unestablished"
                    else:
                        (only,) = possibilities
                        want = "conflict" if len(only) == 2 else "".join(only)
                    got = f.reference(case)
                    assert got["current"] == want
                    assert got["at_issue"] == (batches[0][0] if len(set("".join(batches[:i]))) == 1
                                               else "conflict")
                    assert {s for s, value in got["scope"].items()
                            if value == "latest application"} == {want} & {"A", "B"}


@pytest.mark.parametrize("bad", [2.0, True, "2", 1, 3])
def test_cut_is_exact_not_a_lower_bound(bad):
    case = fixture("same-at-cut")
    case["verifier"]["head"]["cut"] = bad
    assert f.reference(case)["current"] == "unestablished"


@pytest.mark.parametrize("bad", [[], [""], ["C"], [None], "AA", [1]])
def test_malformed_issuance_rejected(bad):
    case = fixture("standalone")
    case["presentation"]["batches"] = bad
    with pytest.raises(ValueError):
        f.reference(case)


def test_reject_promotions_rewrites_and_missing_context():
    rows = f.expected()
    mutations = {
        "standalone": ("current", "A"),
        "cached-conflict": ("at_issue", "conflict"),
        "other-task": ("scope", {"A": "latest application", "B": "unknown"}),
        "previous-cut": ("current", "A"),
        "head-behind-cache": ("current", "A"),
        "same-height-different-log": ("current", "B"),
        "erased-boundary": ("current", "A"),
        "later-agreement": ("current", "unestablished"),
        "B-at-cut": ("as_of", None),
    }
    for name, (field, value) in mutations.items():
        rows[f"freshness/{name}/3-8"][field] = value
    report = f.compare(rows)
    assert len(report["matches"]) == 57 - len(mutations)
    assert {key: row["differing_fields"] for key, row in report["disagreements"].items()} == {
        f"freshness/{name}/3-8": [field] for name, (field, _) in mutations.items()
    }


def test_cli_separate_profile(tmp_path, monkeypatch, capsys):
    def run(*flags):
        monkeypatch.setattr("sys.argv", ["suite", "--freshness", *flags])
        code = suite.main()
        return code, json.loads(capsys.readouterr().out)

    code, inputs = run("--inputs")
    assert code == 0 and len(inputs) == 57
    assert all(set(case) == {"epochs", "presentation", "verifier"} for case in inputs.values())
    code, rows = run("--reference")
    assert code == 0 and rows == f.expected()
    path = tmp_path / "adapter.json"
    path.write_text(json.dumps(rows))
    assert run("--compare", str(path)) == (0, {"matches": sorted(inputs), "disagreements": {}})
    del rows[next(iter(rows))]
    rows["extra"] = {}
    path.write_text(json.dumps(rows))
    code, report = run("--compare", str(path))
    assert code == 1 and len(report["disagreements"]) == 2
    assert len(suite.expected()) == 51


def test_false_completeness_breaks_the_guarantee():
    # A knowingly incomplete fixture supplied *as trusted* defeats this model.
    # Pin the limitation so that a successful replay is never read as authentication.
    fresh = fixture("same-at-cut")
    actual = fixture("later-conflict")
    assert fresh["presentation"] == actual["presentation"]
    assert f.reference(fresh)["current"] == "A"
    assert f.reference(actual)["current"] == "conflict"
    fresh["verifier"]["retained"] = actual["verifier"]["head"]["batches"]
    assert f.reference(fresh)["current"] == "inconsistent"
