"""Direct truth-table and crossing-block tests, distinct from the registered enumeration."""
from collections import defaultdict
import importlib.util
from itertools import product
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math024'
SPEC = importlib.util.spec_from_file_location('interaction', ROOT/'audit.py')
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def test_registered_panel():
    panel = a.run()
    assert panel == json.loads((ROOT/'panel.json').read_text())
    assert panel['qualifying'] == 36 and panel['best_ratio_units_4096'] == 18432
    assert a.classify(a.TABLE) == (2, 3, 2048, False)
    assert panel['violations_eighth'] == 3


def physical(x):
    # Direct cubic in four leaves and two child controls.
    p, q, r, s, u, v = [1-2*((x >> i) & 1) for i in range(6)]
    return (2*(p*q+r*s) + u*(p-q)*(r+s) - v*(p+q)*(r-s))//4


def loop(x, word):
    # Root switch is bit 6. It controls which child B visits.
    for letter in word:
        if letter == 'A':
            x ^= 64
        else:
            child = (x >> 6) & 1
            x ^= 1 << (2*child+((x >> (4+child)) & 1))
    return x


def test_actual_gates_and_conditional_laws():
    means = defaultdict(int)
    for x in range(128):
        assert loop(x, 'AABB') == x
        z = loop(x, 'ABAB')
        assert loop(z, 'ABAB') == x
        assert physical(x) == a.TABLE[a.ROLES[x % 64]] == -physical(z)
        for bank in (x ^ z, 15 ^ x ^ z):
            means[x >> 4, bank, x & bank] += physical(x)
    assert len(means) == 64 and set(means.values()) == {0}


def direct_weights():
    weights = {}
    for m in range(64):
        s = sum(physical(x)*(-1)**((m & x).bit_count()) for x in range(64))
        if s:
            weights[m] = s*s//256
    assert sum(weights.values()) == 16
    return weights


def matchings(s):
    if not s:
        yield ()
        return
    i, *rest = s
    for j in rest:
        for p in matchings([x for x in rest if x != j]):
            yield ((1 << i) | (1 << j), *p)


def test_every_perfect_matching_on_two_copies():
    w = direct_weights()
    joint = {x | (y << 6): u*v for x, u in w.items() for y, v in w.items()}
    totals = [sum(weight for x, weight in joint.items()
                  if all((x & pair) in (0, pair) for pair in p))
              for p in matchings(range(12))]
    assert len(totals) == 10395 and max(totals) == 64


def test_crossing_hyperedges_and_inactive_pins():
    rng = random.Random(3524)
    w = direct_weights()
    # Enumerate assignments to entire blocks instead of tensor contraction.
    for k in range(3, 8):
        for _ in range(40):
            wires = list(range(6*k+2))
            rng.shuffle(wires)
            b = rng.randint(2, 10)
            blocks = [sum(1 << j for j in wires[i::b]) for i in range(b)]
            assert min(m.bit_count() for m in blocks) >= 2
            mass = 0
            for flags in product((0, 1), repeat=b):
                x = sum(m*f for m, f in zip(blocks, flags))
                value = 1
                for _ in range(k):
                    value *= w.get(x & 63, 0)
                    x >>= 6
                if x == 0:
                    mass += value
            assert mass <= 8**k


def test_odd_projection_and_repetition():
    # Signed real tables, including functions even under global reversal.
    for values in product((-1, 0, 1), repeat=4):
        V = 4*sum(z*z for z in values)-sum(values)**2
        if not V:
            continue
        options = [[values[x]-values[x ^ t] for x in range(4)] for t in range(4)]
        t = max(range(4), key=lambda j: sum(z*z for z in options[j]))
        odd = options[t]
        assert 2*sum(z*z for z in odd) >= V
        copies = [2+((t >> i) & 1) for i in range(2)]
        for bits in product((-1, 1), repeat=sum(copies)):
            def evaluate(signs):
                index = sum((group.count(-1) % 2) << i for i, group in enumerate(
                    (signs[:copies[0]], signs[copies[0]:])))
                return odd[index]
            assert evaluate(bits) == -evaluate(tuple(-b for b in bits))


def test_pair_masking_control():
    # Perfect reversal and both forms of blindness alone allow full retention.
    f = tuple(a.sign(x, 0)*a.sign(x, 2) for x in range(16))
    assert a.hidden(f) and a.classify(f) == (2, 2, 4096, True)
    assert a.walsh([f[j] for j in a.ROLES]) == {3: 64}


def test_low_band_on_odd_waves():
    from fractions import Fraction as Q

    spec = importlib.util.spec_from_file_location('interaction_wave', ROOT/'wave.py')
    wave = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wave)
    for h in (1, 3, 5, 7, 9, 15, 21):
        v, share, err, peak = wave.layers(h)
        assert v >= Q(5, 36) and peak <= Q(1, 6*h*h)
        assert v*(1-share) <= err <= Q(5, 324)
        assert Q(8, 9) <= share <= 1
    assert Q(98972511, 10**8) < share < Q(98972513, 10**8)
