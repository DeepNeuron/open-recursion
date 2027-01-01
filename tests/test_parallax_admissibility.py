"""Independent forward path semantics for the PARALLAX transfer checker."""
from itertools import product

import pytest

from research.parallax.admissibility import checker as c


def test_cases_and_minimal_repair():
    rows = c.load_cases(c.CASES)
    assert len(rows) == 10
    for row in rows.values():
        assert c.evaluate(row)["grade"] == row["expected"]
    lost = rows["summary-lost-cutoff"]
    report = c.evaluate(lost)
    assert report["direct"] and not report["via_premise"]
    assert report["witness"]["path"] == ["issued-only", "open", "conflict"]
    repaired = dict(lost, premise=report["weakest_refinement"])
    assert repaired["premise"] == ["also-covered", "confirmed-at-cut"]
    assert c.evaluate(repaired) == c.evaluate(rows["summary-kept-cutoff"])
    assert c.evaluate(rows["true-target-unproved-premise"])["direct"]


def test_flat_composite_cannot_decide():
    rows = c.load_cases(c.CASES)
    good, lost = (rows[k] for k in ("all-branches-covered", "flattening-hides-gap"))

    def flatten(row):
        return {(x, z) for x, mids in row["first"] for m in mids for z in dict(row["second"])[m]}

    assert flatten(good) == flatten(lost)
    assert c.evaluate(good)["via_premise"]
    assert not c.evaluate(lost)["via_premise"]
    assert c.evaluate(lost)["witness"] == {
        "reason": "missing continuation", "path": ["sample", "stress"],
    }


def test_every_binary_model_against_forward_paths():
    # All two-by-two relations on each leg. Materialize *maximal* paths
    # starting at each source, including those that end before the target.
    states = ["0", "1"]
    subsets = [[], ["0"], ["1"], states]
    relations = [list(map(list, zip(states, pair))) for pair in product(subsets, repeat=2)]
    count = 0
    for first, second in product(relations, repeat=2):
        paths = [(x,) for x in states]
        for depth, relation in enumerate((first, second), 1):
            edges = dict(relation)
            extended = []
            for path in paths:
                if len(path) < depth or not edges[path[-1]]:
                    extended.append(path)
                else:
                    extended.extend(path + (y,) for y in edges[path[-1]])
            paths = extended
        for goal in subsets:
            bad = {path[0] for path in paths if len(path) != 3 or path[-1] not in goal}
            for e, p in product(subsets, repeat=2):
                result = c.assess(evidence=e, premise=p, first=first, second=second,
                                  outcomes=states, goal=goal)
                direct = bool(e) and bad.isdisjoint(e)
                # Test reuse against every nonempty possible replacement record for P.
                covers = bool(e) and set(e) <= set(p)
                reusable = covers and all(bad.isdisjoint(r) for r in subsets if r and set(r) <= set(p))
                assert result["direct"] == direct
                assert result["via_premise"] == reusable
                assert set(result["safe_sources"]) == set(states) - bad
                if not e:
                    want = "empty_evidence"
                elif not covers:
                    want = "premise_unproved"
                elif not direct:
                    want = "blocked"
                elif not reusable:
                    want = "evidence_only"
                    repairs = [set(r) for r in subsets if set(e) <= set(r) <= set(p)
                               and bad.isdisjoint(r)]
                    largest = set(result["weakest_refinement"])
                    assert largest in repairs and all(r <= largest for r in repairs)
                else:
                    want = "transfers" if bad else "background"
                assert result["grade"] == want
                witness = result["witness"]
                if want in ("blocked", "evidence_only", "transfers"):
                    path = tuple(witness["path"])
                    assert path in paths and (len(path) != 3 or path[-1] not in goal)
                    assert witness["reason"] == ("target false" if len(path) == 3
                                                 else "missing continuation")
                    domain = {"blocked": set(e), "evidence_only": set(p) - set(e),
                              "transfers": set(states) - set(p)}
                    assert path[0] in domain[want]
                elif want == "premise_unproved":
                    assert witness["path"][0] in set(e) - set(p)
                else:
                    assert witness is None
                count += 1
    assert count == 16_384


def test_omitted_branch_is_an_external_assumption():
    row = c.load_cases(c.CASES)["same-successful-path-plus-failure"]
    assert not c.evaluate(row)["via_premise"]
    # A supplied model that silently omits a reachable failure can grant a false positive.
    row["first"][0][1].remove("stress")
    assert c.evaluate(row)["via_premise"]


def test_duplicates_and_order_are_immaterial():
    row = c.load_cases(c.CASES)["same-successful-path-plus-failure"]
    before = c.evaluate(row)
    row["first"][0][1] = ["stress", "routine", "routine", "routine"]
    row["second"].reverse()
    row["evidence"] *= 4
    assert c.evaluate(row) == before


@pytest.mark.parametrize("field,value", [
    ("first", [["x", ["ghost"]]]), ("second", [["x", ["pass"]], ["x", []]]),
    ("goal", ["unknown"]), ("evidence", ["ghost"]), ("evidence", "sample"),
    ("premise", [""]), ("outcomes", []), ("first", []), ("second", [["run", [True]]]),
])
def test_bad_domains_fail_closed(field, value):
    row = c.load_cases(c.CASES)["no-consistent-world"]
    with pytest.raises(ValueError):
        c.evaluate(dict(row, **{field: value}))


def test_duplicate_json_key_is_rejected(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text('[{"id":"x","premise":[],"premise":["x"]}]')
    with pytest.raises(ValueError, match="duplicate"):
        c.load_cases(path)
