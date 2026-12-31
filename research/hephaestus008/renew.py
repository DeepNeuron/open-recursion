"""Diagnose exact replay and synthesize a minimum-budget renewal search."""
from functools import lru_cache
from itertools import permutations
import json

from research.hephaestus006.realize import PRICES

PULSES = {'flush': 1, 'rearm': 2}
SETUP = 4
SITES = (8, 9, 3)
ONE, PAIR = SITES[:1], SITES[:2]


def fee(program):
    return sum(PULSES[x] for x in program)


def price(program, panel):
    return SETUP + fee(program) + sum(PRICES[i-1] for i in panel)


PROGRAMS = tuple(sorted((p for k in range(len(PULSES)+1)
                         for p in permutations(PULSES, k)), key=lambda p: (fee(p), p)))


def name(p):
    return ' then '.join(p) or 'idle'


def residual(t):
    """Exact masses per 1000 from the pairwise profile in 006."""
    return (970-t, t, t, 10-t, t, 10-t, 10-t, t)


def enough(s, p):
    return 20 * 98**s * 97**p <= 100**(s+p)


@lru_cache(maxsize=None)
def synthesize(program):
    """Optimize a dedicated block. A final pair seals the block."""
    a, b = price(program, ONE), price(program, PAIR)
    n = 0
    while not enough(0, n):
        n += 1
    options = []
    for s in range(n*b//a + 1):
        for p in range(n+1):
            if enough(s, p):
                options.append((a*s+b*p, s, p))
                break
    cost, s, p = min(options)
    if not p:
        raise ValueError('this optimum needs a separate attribution argument')
    return cost, (ONE,)*s + (PAIR,)*p


def project(word, panel):
    # Integer words use bits 2,1,0 for sites 3,8,9 respectively.
    return tuple((word >> {3: 2, 8: 1, 9: 0}[i]) & 1 for i in panel)


def session(previous):
    """Supply a trusted starting word, then send exactly the requested bits.

    Yields (program, sites, cumulative cost). Returns a witnessed program
    or None. The empty tuple means idle succeeded. Never reuse the witness.
    """
    if type(previous) is not int or not 0 <= previous < 8:
        raise ValueError('expected a three-bit previous residual')
    spent = 0
    for program in PROGRAMS:
        for panel in synthesize(program)[1]:
            spent += price(program, panel)
            obs = yield program, panel, spent
            if (not isinstance(obs, tuple) or len(obs) != len(panel) or
                    any(type(x) is not int or x not in (0, 1) for x in obs)):
                raise ValueError('invalid residuals, abort')
            if obs != project(previous, panel):
                return program
    return None


def mass(previous, panel, t):
    return sum(n for w, n in enumerate(residual(t))
               if project(previous, panel) == project(w, panel))


@lru_cache(maxsize=None)
def miss(previous, program, t):
    """Numerator of survival under renewal. Each denominator is 1000."""
    total = 1
    for panel in synthesize(program)[1]:
        total *= mass(previous, panel, t)
    return total


def evaluate(mask, previous, t):
    """Exact (numerator, denominator) for failure to find a minimum.

    After a matching final pair, the two purchased coordinates are
    known, even when site 3 has changed. Later panels only use 8 and 9.
    """
    active = [p for k, p in enumerate(PROGRAMS) if mask & (1 << k)]
    if not active:
        return None
    num = den = 1
    for p in active:
        if fee(p) == fee(active[0]):
            num *= miss(previous, p, t)
            den *= 1000**len(synthesize(p)[1])
    return num, den


def report():
    blocks = []
    for p in PROGRAMS:
        cost, panels = synthesize(p)
        s, n = panels.count(ONE), panels.count(PAIR)
        blocks.append(dict(program=name(p), fee=fee(p), singles=s, pairs=n,
                           cost=cost, worst_miss=98**s * 97**n / 100**(s+n)))
    worst = (0, 1)
    cases = abstain = 0
    for mask in range(1 << len(PROGRAMS)):
        for w in range(8):
            for t in (0, 10):
                cases += 1
                outcome = evaluate(mask, w, t)
                if outcome is None:
                    abstain += 1
                    continue
                a, b = outcome
                if a*worst[1] > b*worst[0]:
                    worst = a, b
    # Outside the stable model, a change is compatible with partial replay.
    # A 50% refresh, 50% retention kernel started at 000 (t=0).
    # After matching site 8, the hidden site 9 might already differ.
    # Propagate the entire latch distribution, with denominator 2000 per step.
    weights = [1] + [0]*7
    panels = synthesize(())[1]
    for panel in panels:
        prev = sum(weights)
        weights = [(1000*old + prev*n) if project(i, panel) == project(0, panel) else 0
                   for i, (old, n) in enumerate(zip(weights, residual(0), strict=True))]
    return dict(blocks=blocks, minimum=sum(b['cost'] for b in blocks),
                all_pair=99*sum(price(p, PAIR) for p in PROGRAMS),
                all_full=99*sum(price(p, SITES) for p in PROGRAMS),
                endpoint_cases=cases, all_frozen_cases=abstain,
                worst_miss=worst[0]/worst[1], guarantee=20*worst[0] <= worst[1],
                intermittent_endorsement=1-sum(weights)/2000**len(panels))


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
