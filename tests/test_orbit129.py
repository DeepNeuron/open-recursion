"""Synthetic localization tests. The upstream replay is a separate check."""
from copy import deepcopy

import pytest

from research.parallax.orbit129.measure import BASE, NAMED, check_sources, measure


def test_public_proof_terms_are_held_fixed():
    original, named = BASE.read_text(), NAMED.read_text()
    check_sources(original, named)
    with pytest.raises(ValueError, match="statement"):
        check_sources(original, named.replace("≤ R := by", "< R := by"))
    with pytest.raises(ValueError, match="inference"):
        check_sources(original, named.replace("exact sum_le_sum", "exact invalid"))


def example():
    text = "theorem probe : True := by\n  exact α\n  exact β"
    data = text.encode()
    starts = [data.index(("exact " + letter).encode()) for letter in "αβ"]
    steps = []
    nodes = []
    for i, start in enumerate(starts):
        end = data.index(b"\n", start) if i == 0 else len(data)
        steps.append(dict(leanRange=dict(startByte=start, endByte=end),
                          leanExcerpt=data[start:end].decode()))
        nodes.append(dict(opaque=False, termInfoCount=1,
                          referencedDeclarations=[str(i), "shared"]))
    trace = dict(schema=1, infoTreeEnabled=True, tactics=nodes,
                 declarationRange=dict(startByte=0, endByte=len(data)))
    return text, "probe", trace, steps


def synthetic(source, steps, traces):
    nodes = traces["probe"]["tactics"]
    return dict(observations=[
        dict(id=i, syntax=step["leanExcerpt"], contextAvailable=True,
             assignedProofTermsClosed=node.get("closed", True), assignedProofTermCount=1,
             referencedDeclarations=node["referencedDeclarations"])
        for i, (step, node) in enumerate(zip(steps, nodes, strict=True))],
        steps=[dict(containedObservationIds=[i], overlapObservationIds=[], status="inside")
               for i in range(2)])


def test_distinct_terms_and_pooled_references():
    args = example()
    assert measure(*args, synthetic)["distinguished"] == 2
    for node in args[2]["tactics"]:
        node["referencedDeclarations"] = ["pooled"]
    assert measure(*args, synthetic)["distinguished"] == 0


@pytest.mark.parametrize("change", [{"opaque": True}, {"termInfoCount": 0}, {"closed": False}])
def test_weak_observations_cannot_establish_separation(change):
    args = example()
    args[2]["tactics"][0].update(change)
    assert measure(*args, synthetic)["distinguished"] == 0


def test_missing_and_stale_inputs_fail():
    args = example()
    args[2]["tactics"] = []
    with pytest.raises(ValueError, match="missing"):
        measure(*args, synthetic)
    args = example()
    args[3][1]["leanExcerpt"] = "exact γ"
    with pytest.raises(ValueError, match="stale"):
        measure(*args, synthetic)
    args = example()
    args[3][1] = deepcopy(args[3][0])
    with pytest.raises(ValueError, match="overlapping"):
        measure(*args, synthetic)


def test_shared_overlap_is_inconclusive():
    def shared(*args):
        row = dict(containedObservationIds=[], overlapObservationIds=[1],
                   status="partial_overlap_only")
        return dict(steps=[row, row], observations=[])
    assert measure(*example(), shared) == {"distinguished": 0, "overlap_only_shared": 2}


def test_cannot_reuse_one_observation_twice():
    def repeated(*args):
        result = synthetic(*args)
        result["steps"][1]["containedObservationIds"] = [0]
        return result
    with pytest.raises(ValueError, match="double-counted"):
        measure(*example(), repeated)
