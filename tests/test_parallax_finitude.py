import pytest

from research.parallax.finitude.challenge import run
from research.parallax.finitude.infer import Claim, audit

A = Claim("a", "", True)
BB = Claim("bb", "", True)
BA = Claim("ba", "b", True)


def test_one_hole_even_though_each_button_repeats():
    open_case = audit("ab", {"loops": (A, BB)})
    assert open_case.verdict == "undetermined"
    assert open_case.graph.gap() == (1, 0)
    assert open_case.graph.classes[1] == ("b",)
    closed = audit("ab", {"loops": (A, BB, BA)})
    assert (closed.verdict, closed.upper) == ("finite", 2)
    assert closed.graph.edges == ((0, 1), (1, 0))
    assert audit("abc", {"loops": (A, BB, BA)}).verdict == "undetermined"


def test_no_trusted_individual_source():
    reports = {"two": (Claim("aa", "", True),), "three": (Claim("aaa", "", True),)}
    assert audit("a", reports).upper == 1
    assert audit("a", reports, 1).upper == 3
    assert audit("a", reports, 2).verdict == "undetermined"


def test_delete_whole_sources_and_retain_inconsistent_branches_only_as_exclusions():
    # The second source contradicts determinism on its own.
    bad = (A, Claim("aa", "", False))
    assert audit("a", {"bad": bad}).verdict == "inconsistent"
    sol = audit("a", {"bad": bad, "good": (A,)}, faults=1)
    assert sol.upper == 1 and sol.removed == ("bad",)
    assert audit("a", {"copies": (A,) * 50}, faults=1).verdict == "undetermined"


def test_chained_propagation_and_distinctness():
    r = {"data": (Claim("a", "b", True), Claim("aaba", "baba", False))}
    assert audit("ab", r).verdict == "inconsistent"
    # There is no cancellation assumption on the last letter.
    r = {"data": (Claim("aa", "ba", True), Claim("a", "b", False))}
    assert audit("ab", r).verdict == "undetermined"


def test_bound_is_derived_from_evidence():
    for n in (1, 2, 13, 101):
        r = {"path": (Claim("a" * n, "", True),)}
        assert audit("a", r).upper == n
    assert audit("a", {"tail": (Claim("a" * 15, "a" * 41, True),)}).upper == 41


def test_empty_and_difference_only_controls():
    assert audit("", {}).upper == 1
    assert audit("a", {}).verdict == "undetermined"
    r = {"panel": tuple(Claim("", "a" * i, False) for i in range(1, 60))}
    assert audit("a", r).verdict == "undetermined"
    assert audit("", {"bad": (Claim("", "", False),)}).verdict == "inconsistent"


@pytest.mark.parametrize("alphabet,reports,f", [
    ("aa", {}, 0), ("a", {"s": (BA,)}, 0), ("ab", {"": (A,)}, 0),
    ("ab", {"s": (Claim("a", "", 1),)}, 0), ("ab", {}, True), ("ab", {}, -1),
])
def test_bad_inputs(alphabet, reports, f):
    with pytest.raises(ValueError):
        audit(alphabet, reports, f)


def test_independent_partition_enumeration():
    assert run() == (403, {("undetermined", None): 33334, ("finite", 1): 311,
                           ("inconsistent", None): 694, ("finite", 2): 230})
