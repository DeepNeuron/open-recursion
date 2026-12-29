"""Independent representations and failure controls for collective response."""
from fractions import Fraction as Q
import importlib.util
from itertools import product
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math020'
SPEC = importlib.util.spec_from_file_location('math020_audit', ROOT/'audit.py')
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


def test_registered_panel():
    assert audit.run() == json.loads((ROOT/'panel.json').read_text())


def test_endpoint_polynomial_degree_by_finite_differences():
    for m in range(1, 12):
        v = [audit.fejer(19, m, k) for k in range(20)]
        for _ in range(m):
            v = [b-a for a, b in zip(v, v[1:])]
        assert set(v) == {0}


def test_overlapping_edges_cancel_by_parity():
    # Toggle both endpoints of independently drawn edges on a four-site path.
    edges = [3, 6, 12]
    for x in range(16):
        broken = sum((x & e).bit_count()%2 for e in edges)
        for p in [Q(1, 2), Q(7, 16), Q(1, 7)]:
            average = 0
            for picks in product([0, 1], repeat=3):
                mask = 0
                for b, e in zip(picks, edges):
                    if b:
                        mask ^= e
                average += (-1)**((x & mask).bit_count())*p**sum(picks)*(1-p)**(3-sum(picks))
            assert average == (1-2*p)**broken


def test_cheaper_scalar_moment_matching_is_insufficient():
    # Both constant counts are one. A fixed site sees their different labels.
    row_a, row_b = 1, 2
    assert row_a.bit_count() == row_b.bit_count()
    assert row_a & 1 != row_b & 1


def test_right_squares_by_closed_form():
    # Independent factorial formula for the off-endpoint weights.
    for s in (2, 4, 7):
        nodes = [0, 1]+[16*i*i for i in range(1, s+1)]
        weights = [Q(1, audit.prod(x-y for y in nodes if x != y)) for x in nodes]
        for i in range(1, s+1):
            assert abs(weights[i+1]/weights[0]) == Q(
                2*comb(2*s, s-i), (16*i*i-1)*comb(2*s, s))


def test_masked_signal_can_be_seen_on_five_payload_sites():
    # Four individual address bits and the signal determine the parity.
    obs = sum(1 << j for j in (8, 12, 16, 20, 24))
    assert audit.reduced(audit.toy(0, False), obs) != audit.reduced(audit.toy(1, False), obs)


def test_post_panel_variance_and_degree_price():
    # Evaluate the outer sine polynomial by a binomial expansion.
    # Sum its Walsh levels by Krawtchouk coefficients, independently
    # compute total influence by edge differences and check the gap.
    for m in (1, 3, 5, 7, 9, 11):
        h = m*m
        def amplitude(j):
            x = Q(h-2*j, 2*h)
            return sum((-1)**l*comb(m, 2*l+1)*x**(2*l+1)*(1-x*x)**((m-1)//2-l)
                       for l in range((m+1)//2))
        values = [amplitude(j) for j in range(h+1)]
        var = sum(comb(h, j)*v*v for j, v in enumerate(values))/2**h
        total = h*sum(comb(h-1, j)*(values[j]-values[j+1])**2
                      for j in range(h))/2**(h+1)
        assert var >= Q(5, 36) and total <= Q(1, 3)
        levels = []
        for k in range(1, m+1, 2):
            amp = sum(v*sum((-1)**r*comb(k, r)*comb(h-k, j-r)
                            for r in range(min(k, j)+1))
                      for j, v in enumerate(values))/2**h
            levels.append((k, comb(h, k)*amp*amp))
        assert levels[-1][1] > 0
        assert sum(w for _, w in levels) == var
        assert sum(k*w for k, w in levels) == total
        assert sum(w*Q(1953, 2144)**k for k, w in levels) > Q(3, 4)*var
