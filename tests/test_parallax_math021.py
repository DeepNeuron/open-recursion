"""Cross-check transport with direct paths, spectra and deliberately broken assumptions."""
from fractions import Fraction as Q
import importlib.util
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math021'
SPEC = importlib.util.spec_from_file_location('math021_audit', ROOT/'audit.py')
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def test_registered_panel():
    assert a.run() == json.loads((ROOT/'panel.json').read_text())


def test_selected_subtree_recursion():
    # Every nonroot node nominates a data sign via its own lower switches.
    def routed(x, v, n):
        if v >= n-1:
            return 1-2*((x >> v) & 1)
        return routed(x, 2*v+1+((x >> v) & 1), n)

    for h in (1, 2, 3):
        n = 2**h
        for x in range(1 << (2*n-1)):
            assert a.value(x, h) == sum(routed(x, v, n) for v in range(n-1)) + routed(x, 0, n)


def test_independent_fixed_flip_search():
    for h in (1, 2):
        n = 2**h
        vals = [a.value(x, h) for x in range(2**(2*n-1))]
        best = max(sum((v-vals[i ^ q])**2 for i, v in enumerate(vals))
                   for q in range(len(vals)) if q.bit_count() <= h+1)
        assert Q(best, 4*len(vals)*n*n) == Q(a.direct(h)['best_fixed'])


def test_homogeneous_restriction_energy():
    # Adaptive read trees. The new value at each leaf is a permutation
    # inside its fixed control fiber. Test all ternary level polynomials.
    n = 4
    xs = range(1 << n)
    choices = [(1, 2), (1, 3), (2, 3)]
    for lo, hi in choices:
        sets = [1 | (1 << (hi if x & 1 else lo)) for x in xs]
        for degree in (1, 2, 3, 4):
            masks = [s for s in xs if s.bit_count() == degree]
            chars = {s: [(-1)**((x & s).bit_count()) for x in xs] for s in masks}
            for signs in product((-1, 0, 1), repeat=len(masks)):
                c = dict(zip(masks, signs))
                full = [sum(c[s]*chars[s][x] for s in masks) for x in xs]
                residual = [sum(c[s]*chars[s][x] for s in masks if s & sets[x]) for x in xs]
                replay = sum(c[s]**2 for q in sets for s in masks if s & q)
                assert sum(z*z for z in residual) == replay
                assert sum((full[x]-full[x ^ (sets[x]-1)])**2 for x in xs) <= 4*replay


def test_one_bad_endpoint_breaks_the_bound():
    # Set all negative signs to positive. Uniform input, biased endpoint.
    n = 6
    scores = [((2*x.bit_count())**2) for x in range(2**n)]
    assert sum(scores) > 4*n*2**n


def test_order_and_budget_are_separate():
    for h in (1, 2, 3, 4):
        n = 2**h
        for x in range(1 << (n-1)):
            p, q = a.choice(x, h)
            r, s = a.choice(x ^ 1, h)
            assert q & s == 1 and (q | s).bit_count() == 2*h+1
            assert a.word(x, h, 'ABAB') == x ^ (1 << p) ^ (1 << r)
            assert a.word(x, h, 'AABB') == x


def test_post_panel_grouped_words_and_interleavings():
    for h in (1, 2, 3, 4):
        n = 2**h
        # Evaluate the two special payload signs on all four assignments.
        # Check that all other coefficients are invariant under the root flip.
        for x in (0, 1, (1 << (n-1))-1, 13 & ((1 << (n-1))-1)):
            left, right = [a.choice(x ^ i, h)[0] for i in (0, 1)]
            for j in set(range(n-1, 2*n-1))-{left, right}:
                assert a.value(x ^ (1 << j), h) == a.value(x ^ 1 ^ (1 << j), h)
            for length in range(5):
                for letters in product('AB', repeat=length):
                    w = ''.join(letters)
                    total = 0
                    for s, t in product(range(2), repeat=2):
                        y = x | (s << left) | (t << right)
                        total += (a.value(y, h)-a.value(a.word(y, h, w), h))**2
                    assert total <= 16*(2*h*h+2)
                    if w == ''.join(sorted(w)) or w == ''.join(sorted(w, reverse=True)):
                        assert total <= 16*(h+1)**2
                    if w in ('ABAB', 'BABA'):
                        assert total == 16*(2*h*h+2)


def test_post_panel_exact_barrier():
    from math import comb
    for m in (3, 5, 9, 15, 21, 31):
        n = m*m
        def y(j):
            x = Q(2*j-n, 2*n)
            prev, cur = x, 3*x-4*x**3
            for _ in range(3, m, 2):
                prev, cur = cur, 2*(1-2*x*x)*cur-prev
            return cur
        values = [y(j) for j in range(n+1)]
        f = [1-(8*u-1)**2/81 for u in values]
        law = [Q(comb(n, j), 2**n) for j in range(n+1)]
        assert all(0 <= v <= 1 for v in f)
        assert sum(p for p, u in zip(law, values) if u >= Q(1, 4)) >= Q(11, 270)
        score = sum(p*(v-w)**2/4 for p, v, w in zip(law, f, reversed(f)))
        assert score >= Q(16, 81)**2*Q(5, 36)
        for j in range(n+1):
            for k in range(j+1, min(j+m//8, n)+1):
                u, v = sorted((values[j], values[k]))
                assert 3*(v-u)**2 <= Q(1, 16)
                if u <= Q(1, 8) <= v:
                    assert max(f[j], f[k]) >= Q(242, 243)
        assert sum(p*abs(2*j-n) for j, p in enumerate(law)) <= m


def test_post_panel_minimal_reflection_is_uniform():
    from math import comb
    n = 9
    probs = [Q(0)]*(1 << n)
    for x in range(1 << n):
        count = x.bit_count()
        available = [j for j in range(n) if (x >> j & 1) == int(count*2 > n)]
        k = abs(count*2-n)
        for move in a.combinations(available, k):
            out = x ^ sum(1 << j for j in move)
            assert out.bit_count() == n-count
            probs[out] += Q(1, comb(len(available), k))
    assert set(probs) == {Q(1)}


def test_post_panel_prefix_reach():
    # All two-character sums and differences on a height-two routing tree.
    # No restriction that the function be linear in the leaf data.
    from itertools import combinations
    xs = range(128)
    flips = [1 << a.choice(x, 2)[0] for x in xs]
    paths = sorted({a.choice(x, 2)[1] for x in xs})
    leaves = 120
    chars = [[1-2*((s & x).bit_count()%2) for x in xs] for s in xs]
    for s, t in combinations(range(1, 128), 2):
        for sign in (-1, 1):
            table = [v+sign*w for v, w in zip(chars[s], chars[t])]
            score = Q(sum((v-table[x ^ flips[x]])**2 for x, v in enumerate(table)), 512)
            for r in (0, 1, 2):
                touched = [0] if r == 0 else [1] if r == 1 else [3, 5]
                possible = [[leaves], [24, 96], [path & leaves for path in paths]][r]
                def hit(sets):
                    return Q(sum(bool(z & mask) for z in sets for mask in (s, t)), len(sets))
                prefix = r*hit(touched)
                tail = hit(possible)
                assert tail <= Q((s & leaves).bit_count()+(t & leaves).bit_count(), 2**r)
                excess = score-prefix-tail
                assert excess <= 0 or excess**2 <= 4*prefix*tail


def test_exploratory_phase_full_cube():
    # Check the half-turn in integers, then compare the real scores and
    # individual derivatives by direct evaluation, with no Walsh transform.
    from math import fsum, pi, sin
    for h in (2, 3):
        n = 2**h
        b = h+1
        raw = [a.value(x, h) for x in range(1 << (2*n-1))]
        f = [sin(pi*w/(2*b)) for w in raw]
        assert abs(fsum(f)) < 1e-10
        def score(gate):
            return fsum((v-f[gate(x)])**2 for x, v in enumerate(f))/(4*len(f))
        for x, w in enumerate(raw):
            y = a.word(x, h, 'B')
            assert abs(w-raw[y]) == 2*b
            assert abs(f[x]+f[y]) < 1e-12
            loop = a.word(x, h, 'ABAB')
            assert (w-raw[loop]) % (4*b) in (4, 4*b-4)
        v = fsum(z*z for z in f)/len(f)
        m = max(score(lambda x: x ^ (1 << i)) for i in range(2*n-1))
        assert abs(score(lambda x: a.word(x, h, 'B'))-v) < 1e-12
        assert v <= b*b*m+1e-12 and b*b*m <= 3*pi*pi/4+1e-12
        assert score(lambda x: a.word(x, h, 'ABAB')) <= pi*pi/b**2+1e-12


def test_exploratory_phase_many_scales():
    # With all switches left, compute votes by starting at every node.
    from math import cos, exp, pi, prod
    for h in range(2, 17):
        n, b = 2**h, h+1
        votes = [0]*n
        for i in range(1, n):
            j = i
            while j < n:
                j *= 2
            votes[j-n] += 1+(i == 1)
        assert votes.count(1) == n//4 and votes.count(0) == n//2
        assert max(votes) == b and sum(votes) == n
        moment = prod(cos(pi*w/b) for w in votes)
        assert abs(moment) <= exp(-n/(2*b*b))+1e-12
        if h == 16:
            assert (1-moment)/2 > 3*pi*pi/(4*b)
