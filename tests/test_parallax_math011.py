"""Same-author adversarial checks independent of the discovery ranking."""
from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path

import pytest

from research.parallax.math011 import orbits as o, discovery as d, audit


def test_panel():
    report = audit.run()
    assert report == json.loads(Path(audit.__file__).with_name("panel.json").read_text())
    assert report["triangles"]["negative_loops"] == 26244
    assert report["stars"]["partitions_with_signs"] == 2430


def test_wrong_sign_and_invalid_products():
    assert o.gauge([1,2,4], [(1,2,1),(2,4,1),(1,4,-1)]) is None
    assert o.gauge([1,2,4], [(1,2,1),(2,4,-1),(1,4,-1)]) == {1:1,2:1,4:-1}
    assert o.star_candidate({3:1,5:1,6:-1},3) is None
    assert o.star_candidate({3:1,6:1,12:1},4) is None
    with pytest.raises(ValueError):
        o.latent({3:1},[(3,1),(5,1),(6,1)])
    with pytest.raises(ValueError):
        d.swap_energy({1:1},1,1,1)


def test_overlapping_width_and_noise():
    # Six centers with three leaves each. Flip relative signs and inject
    # an inconsistent weaker edge. A single all-edges proposal must fail.
    c = {}
    for i in range(18):
        s = (1 << (i//3)) | (1 << (6+i))
        c[s] = 7*(-1)**i
    c[(1 << 6) | (1 << 7)] = 1
    assert o.star_candidate(c,24) is None
    eligible,best = d.search(c,24)
    # Two leaves in the SAME star give the product of two latent bits.
    # This term survives conditioning and raises the true degree to two.
    assert eligible is None and best["kind"] == "star"
    assert best["degree"] == 2 and best["omitted"] == 0
    assert best["captured"] == 18*49 + Q(1,153)
    # In DIFFERENT stars this extra term involves the two hidden centers
    # and is removed by conditioning. Only this version meets the width.
    del c[(1 << 6) | (1 << 7)]
    c[(1 << 6) | (1 << 9)] = 1
    assert o.star_candidate(c,24) is None
    eligible,best = d.search(c,24)
    assert eligible == best and best["kind"] == "star"
    assert best["degree"] == 1 and best["width"] == 18
    assert best["defect"] == 0 and best["omitted"] == 1
    assert best["captured"] == best["guaranteed"] == 18*49
    # The physical sum has sup norm at most 127 by the triangle inequality.
    assert Q(best["captured"],127**2)**2 <= 4*Q(3*49,127**2)


def test_interleaved_probe_and_projection():
    f = [3,-2,1,0,-3,1,5,2]
    c = o.spectrum(f)
    direct = 0
    for i,j in combinations([1,2,4],2):
        for sign in (-1,1):
            e = sum((v-f[o.swap(x,i,j,sign)])**2 for x,v in enumerate(f))
            assert d.swap_energy(c,i,j,sign) == len(f)*e
            if sign == 1:
                direct += e
    assert d.defect(c,3) == Q(len(f)*direct,6)
    neg = d.triangle(c,1,2,4,1,-1,1)
    assert d.triangle(c,1,2,4,1,-1,-1) is None
    assert neg["loss"] == Q(len(f)*sum((v-f[x ^ 5])**2 for x,v in enumerate(f)),4)
    assert 0 < neg["loss"] <= neg["cap"]


def test_no_pair_support_and_false_certificate():
    # A triple of identical incidence columns is found by the parallel
    # loop even though there are no physical pair coefficients.
    eligible,best = d.search({7:1,56:1},6)
    assert eligible is None and best["kind"] == "fold"
    assert best["captured"] == 2
    # Exact symmetry in a small group cannot invoke the width theorem.
    assert d.assess({1:1,2:1},[(1,1),(2,1)])["eligible"] is False


def test_best_disjoint_independent_fibers():
    # Replay every candidate on one planting without using the Walsh score.
    f = []
    for x in range(64):
        y = [1-2*((x >> i)&1) for i in range(6)]
        z = y[0]*(y[4]+y[2])+y[3]*(y[5]+y[1])
        f.append(48*z-z**3)
    best = max(audit.direct(f, [(s,1-2*((flip >> j)&1)) for j,s in enumerate(p)])
               for p in o.partitions(6) for flip in range(1 << len(p)))
    assert best == Q(5776,3)
    assert best / (sum(v*v for v in f)//64) == Q(361,1110)


def test_positive_loss_fold_and_sign_transport():
    # No pair coefficients. Small discrepancies prevent the exact fold.
    c = {7:9, 56:-9, 1:1, 8:1}
    eligible,best = d.search(c,6)
    assert eligible is None and best["kind"] == "fold"
    assert set(best["variables"]) == {(7,1),(56,-1)}
    assert best["captured"] == 162 and best["omitted"] == 2
    assert best["defect"] == 0
