"""Compare first-principles, forward-only calculations to error propagation."""
from fractions import Fraction as Q
from pathlib import Path
import json

from research.hephaestus003 import instrument as h


def test_unchanged_report_and_minimum():
    r = h.report()
    assert json.dumps(r, indent=2, sort_keys=True) + "\n" == (
        Path(h.__file__).with_name("report.json").read_text())
    assert r["price"] == 13 and r["raw_correcting"] == [127]
    assert r["attempt"] == 6 and r["rows"] == (7, 42, 76)
    assert r["wide_shared_records"] == 42


def test_raw_distance_by_direct_fault_insertion():
    # Precompute full observations with at most one bad read.
    a, b = h.supports((), 127, False)
    for m in h.ALL:
        left = {(s, v & m) for s, v in a}
        right = {(s, v & m) for s, v in b}
        assert left.isdisjoint(right) == (m == 127)


def test_all_injections_and_hidden_target_errors():
    rows, gates, _ = h.synthesize()
    seen = 0
    for label, words in enumerate([h.A, h.B]):
        for x in words:
            s = h.check(x)
            outputs = [h.run(x, gates) ^ h.bit(i) for i in h.OUT]
            outputs += [h.run(x, gates, e) for e in h.patterns(gates, False)]
            for z in outputs:
                seen += 1
                assert h.decode(s, z, rows) == label
    assert seen == 2240


def test_first_gate_obstruction_all_orientations():
    # Same syndrome, exactly the same final seven-bit word.
    for i in h.SITES:
        for j in h.SITES:
            if i == j:
                continue
            k = i ^ j
            for tail in [(), ((k, i),), ((i, k),), ((i, j), (k, j), (i, k))]:
                gates = ((i, j),) + tail
                x, y = h.bit(i), h.bit(j) ^ h.bit(k)
                assert x in h.A and y in h.B and h.check(x) == h.check(y)
                target = h.run(h.bit(j), tail)
                assert target == h.run(x, gates, (h.bit(i),) + (0,)*len(tail))
                assert any(h.run(y, gates, e) == target
                           for e in h.patterns(gates, True)) or (
                    h.run(y, gates) ^ target).bit_count() == 1


def test_three_wire_sharpness_and_four_wire_incidence():
    lines = [d for d in h.DIFF if d.bit_count() == 3]
    assert len(lines) == 7
    assert all(sum(bool(d & h.bit(i)) for d in lines) == 3 for i in h.SITES)
    assert min(m.bit_count() for m in h.SPLIT) == 3
    # Every two-detector propagation pattern is confused with one
    # opposing read error. Propagation to all three collides directly.
    for e in range(8):
        assert ((7 ^ e).bit_count() <= 1) == (e.bit_count() >= 2)


def independent_risk(q, p):
    # Exact forward distribution for each ideal word. No use of the
    # propagated-error histogram, majority polynomial or row search.
    a, b = q.numerator, q.denominator
    u, v = p.numerator, p.denominator
    from collections import Counter
    total = 0
    gates = [(2, 1), (3, 1), (4, 2), (6, 2), (3, 4), (7, 4)]
    for truth, inputs in enumerate([h.A, h.B]):
        for x in inputs:
            s = h.check(x)
            dist = Counter({x: 1})
            for c, t in gates:
                nc, nt = 2**(c-1), 2**(t-1)
                after = Counter()
                for y, w in dist.items():
                    z = y ^ nt if y & nc else y
                    after[z] += w*3*(b-a)
                    for error in (nt, nc, nc+nt):
                        after[z ^ error] += w*a
                dist = after
            for bit in (1, 2, 8):
                after = Counter()
                for y, w in dist.items():
                    after[y] += w*(v-u)
                    after[y ^ bit] += w*u
                dist = after
            for y, w in dist.items():
                votes = [bool(y & 1) ^ (s in (1,2,3)), bool(y & 2) ^ (s in (2,4,6)),
                         bool(y & 8) ^ (s in (3,4,7))]
                if (sum(votes) >= 2) != truth:
                    total += w*(1 if truth else 3)
    return Q(total, 336*(3*b)**6*v**3)


def test_channel_crosscheck_and_crossover():
    p = Q(1, 100)
    r = h.report()
    coeff = [Q(s) for s in r["conditional_errors"]]
    raw = Q(r["raw_risk"])
    # Independent full-word nearest-class decoder, grouped by fault weight.
    assert raw == sum(n*p**k*(1-p)**(7-k)
                      for k, n in enumerate([0, 0, 21, 7, 28, 0, 7, 1]))
    assert coeff[0] < raw < min(coeff[1:])
    for rate, result in r["circuit_risks"].items():
        assert Q(result) == independent_risk(Q(rate), p)
    lo, hi = map(Q, r["bracket"])
    assert hi-lo == Q(1, 10**10)
    assert h.risk(coeff, lo) < raw < h.risk(coeff, hi)
