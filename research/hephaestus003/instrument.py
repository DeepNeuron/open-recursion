"""Readout synthesis and exact finite-channel risks, using integers throughout."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb
import json
from research.hephaestus002.synth import A, B, DIFF, PRICE, SITES, bit, check

ALL = range(128)
OUT = tuple(sorted(SITES, key=lambda i: (PRICE[i-1], i))[:3])
OUT = tuple(sorted(OUT))
READ = sum(map(bit, OUT))
SPLIT = tuple(m for m in ALL if all((m & d).bit_count() % 2 for d in DIFF))


def gate(y, c, t):
    return y ^ bit(t) if y & bit(c) else y


def run(y, gates, errors=()):
    for (c, t), e in zip(gates, errors or [0]*len(gates), strict=True):
        y = gate(y, c, t) ^ e
    return y


def patterns(gates, wide):
    yield (0,)*len(gates)
    for i, (c, t) in enumerate(gates):
        for e in ([bit(t), bit(c), bit(c) | bit(t)] if wide else [bit(t)]):
            yield (0,)*i + (e,) + (0,)*(len(gates)-1-i)


def supports(gates, panel, wide):
    def records(xs):
        for x in xs:
            s = check(x)
            for e in patterns(gates, wide):
                yield s, run(x, gates, e) & panel
            for i in SITES:
                if panel & bit(i):
                    yield s, (run(x, gates) ^ bit(i)) & panel
    return set(records(A)), set(records(B))


def decode(s, z, rows):
    votes = sum(bool(z & bit(i)) ^ bool(m & bit(s))
                for i, m in zip(OUT, rows, strict=True))
    return int(votes >= 2)


def synthesize():
    shortest = min(m.bit_count() for m in SPLIT)
    choices = [[m for m in SPLIT if m.bit_count() == shortest and m & bit(i)]
               for i in OUT]
    for attempt, rows in enumerate(product(*choices), 1):
        gates = tuple((j, i) for i, m in zip(OUT, rows, strict=True)
                      for j in SITES if j != i and m & bit(j))
        a, b = supports(gates, READ, False)
        if a.isdisjoint(b) and all(decode(s, z, rows) == label
                                    for label, support in enumerate((a, b))
                                    for s, z in support):
            return rows, gates, attempt
    raise ValueError("no zero-error design in the frozen search")


def raw_bayes(p):
    # Equal priors, with multiplicity 3 for each A assignment to match B.
    n, d = p.numerator, p.denominator
    weights = [n**e.bit_count() * (d-n)**(7-e.bit_count()) for e in ALL]
    tables = []
    for xs, scale in [(A, 3), (B, 1)]:
        table = Counter()
        for x in xs:
            for e, w in enumerate(weights):
                table[check(x), x ^ e] += scale*w
        tables.append(table)
    return Q(sum(min(tables[0][r], tables[1][r]) for r in tables[0]),
             2*len(B)*d**7)


def fault_counts(gates):
    # Conditional on k affected gates, count output error weights.
    counts = [[0]*4 for _ in range(len(gates)+1)]
    options = [(0, bit(t), bit(c), bit(c) | bit(t)) for c, t in gates]
    for errors in product(*options):
        count = sum(bool(e) for e in errors)
        w = (run(0, gates, errors) & READ).bit_count()
        counts[count][w] += 1
    return counts


def risks(counts, p):
    # Correcting each clean vote for syndrome makes the clean labels
    # identical. The remaining read errors are exchangeable.
    conditional = []
    for w in range(4):
        total = Q(0)
        for e in range(8):
            if (((1 << w)-1) ^ e).bit_count() >= 2:
                total += p**e.bit_count() * (1-p)**(3-e.bit_count())
        conditional.append(total)
    return [sum(a*b for a, b in zip(row, conditional))/sum(row) for row in counts]


def risk(coeff, q):
    n = len(coeff)-1
    return sum(v*comb(n, k)*q**k*(1-q)**(n-k) for k, v in enumerate(coeff))


def report():
    rows, gates, attempt = synthesize()
    good = [m for m in ALL if min((m & d).bit_count() for d in DIFF) >= 3]
    raw = raw_bayes(Q(1, 100))
    counts = fault_counts(gates)
    coeff = risks(counts, Q(1, 100))
    a, b = supports(gates, READ, True)
    values = {str(q): str(risk(coeff, q)) for q in
              [Q(0), Q(1, 10000), Q(1, 1000), Q(1, 100)]}
    lo, hi = 0, 10**10
    if not (risk(coeff, Q(0)) < raw < risk(coeff, Q(1))):
        raise ValueError("no bracket")
    while hi - lo > 1:
        mid = (hi+lo)//2
        if risk(coeff, Q(mid, 10**10)) < raw:
            lo = mid
        else:
            hi = mid
    return dict(out=OUT, rows=rows, gates=gates, attempt=attempt,
                price=len(gates)+sum(PRICE[i-1] for i in OUT),
                raw_correcting=good, wide_shared_records=len(a & b),
                raw_risk=str(raw), circuit_risks=values, counts=counts,
                conditional_errors=list(map(str, coeff)),
                bracket=[str(Q(x, 10**10)) for x in (lo, hi)])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
