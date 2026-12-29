"""Checks for the conditional symmetry argument in RANKS.md."""
from fractions import Fraction
import importlib.util
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math022'
SPEC = importlib.util.spec_from_file_location('rank_audit', ROOT/'ranks.py')
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def test_rank_panel():
    actual = a.run()
    assert json.loads(json.dumps(actual)) == json.loads((ROOT/'ranks.json').read_text())
    assert [x['sampled'] for x in actual['outside']] == ['1/2', '0', '1', '1/2']


def test_selected_switch_is_an_involution():
    def winner(x, node, depth):
        for _ in range(depth):
            node = 2*node+1+((x >> node) & 1)
        return node

    for height in (2, 3, 4):
        n = 2**height
        for x in range(1 << (n-1)):
            for parent in range(n//2-1):
                child = 2*parent+2-((x >> parent) & 1)
                y = x ^ (1 << child)
                assert child == 2*parent+2-((y >> parent) & 1)
                depth = height-(child+1).bit_length()+1
                leaf = winner(x, child, depth)
                losing = 2*child+2-((y >> child) & 1)
                assert leaf == winner(y, losing, depth-1)


def test_independent_role_derivatives():
    # No switch enumeration. For a rank-only lookup the two bottom
    # derivatives agree, and toggling a control transposes two roles.
    roles = list(product((0, 1), repeat=4))
    for signs in product((-1, 1), repeat=12):
        values = {r: signs[6*r[0]+3*r[1]+r[2]+r[3]] for r in roles}
        def flip(r, j):
            return r[:j]+(1-r[j],)+r[j+1:]
        def swap(r, j, k):
            s = list(r)
            s[j], s[k] = s[k], s[j]
            return tuple(s)
        def cost(perm):
            return sum(values[r] != values[perm(r)] for r in roles)
        w, u, v, z = [cost(lambda r: flip(r, j)) for j in range(4)]
        assert v == z
        a.compare(w, u, 4*cost(lambda r: swap(r, 0, 1)))
        a.compare(u, z, 4*cost(lambda r: swap(r, 1, 3)))


def test_dyadic_cutoff_at_thresholds():
    for t in range(1, 100):
        for x in (Fraction(6*j+offset, 2) for j in range(t+1) for offset in (-1, 0, 1)):
            if not 0 < x <= 2*(t+1):
                continue
            y = max([x]+[(x-3*(j+1))*2**j for j in range(t+1)])
            assert x*x <= 24*y
