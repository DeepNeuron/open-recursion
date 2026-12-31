"""One binary readout per fresh input. Integer truth tables, exact comparisons."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
import json

WIRES = (1, 2, 4, 8)
PAIRS = (3, 5, 6, 9, 10, 12)
RESERVED = (7, 11, 13, 14, 15)
RECIPES = tuple(product(range(2), range(16), range(16)))


def target(mask):
    return sum(((mask & x).bit_count() % 2) << x for x in range(16))


def bit(word, x):
    return (word >> x) & 1


def calibration(table):
    return tuple(bit(table, x) for x in (0, *WIRES))


def construct(recipe, feedback):
    """Wire a sensor using only five calibration outcomes, before testing."""
    if recipe not in RECIPES or len(feedback) != 5 or any(
            type(v) is not int or v not in (0, 1) for v in feedback):
        raise ValueError("expected a registered recipe and five binary outcomes")
    start, same, different = recipe
    base, *responses = feedback
    gates = [same if v == base else different for v in responses]

    def read(x):
        state = start
        for gate, wire in zip(gates, WIRES):
            state = bit(gate, 2*state + int(bool(x & wire)))
        return state

    flip = base ^ read(0)
    return sum((read(x) ^ flip) << x for x in range(16))


def hits(a, b):
    return 16 - (a ^ b).bit_count()


def partition(word):
    return word ^ (65535 if word & 1 else 0)


def profile(word):
    # Every task is balanced. The two constant decoders get eight.
    return tuple(8 + abs(hits(word, target(m)) - 8) for m in PAIRS)


def libraries():
    # Each even word fixes the response at zero, choosing one polarity.
    counts, example = Counter(), {}
    for q in range(0, 65536, 2):
        row = profile(q)
        counts[row] += 1
        example.setdefault(row, q)
    best, ties, witness = 0, 0, None
    for a, b in combinations_with_replacement(counts, 2):
        value = sum(map(max, a, b))
        multiplicity = (counts[a]*counts[b] if a != b
                        else counts[a]*(counts[a]+1)//2)
        if value > best:
            best, ties, witness = value, 0, (example[a], example[b])
        if value == best:
            ties += multiplicity
    return dict(partitions=sum(counts.values()), profiles=len(counts),
                single=max(map(sum, counts)), pair_total=best,
                optimal_unordered_pairs=ties, example=witness)


def performance(recipe, tasks):
    return tuple(hits(construct(recipe, calibration(target(m))), target(m)) for m in tasks)


def fitness(raw, pair, rate, fee):
    return 16 + (1-rate)*F(raw, 4) + rate*F(pair, 6) - fee


def shares(weights, library, steps):
    # Equal initial mass for the best library and the whole recipe class.
    mult = Counter(weights)
    maximum = max(weights)
    rows = {}
    for t in steps:
        family = sum(n * w**t for w, n in mult.items())
        total = family + len(weights)*library**t
        rows[t] = dict(constructors=float(family/total),
                       top_recipes=float(mult[maximum]*maximum**t/total))
    return rows


def report():
    lib = libraries()
    rate = F(3, 4)
    fixed = fitness(64, lib['pair_total'], rate, 0)
    # Reserved contexts are evaluated only after the winner set is fixed.
    scores = [(sum(performance(r, WIRES)), sum(performance(r, PAIRS))) for r in RECIPES]
    def contest(shift, fee):
        return [fitness(a, b, shift, fee) for a, b in scores]
    weights = contest(rate, 2)
    winners = [r for r, w in zip(RECIPES, weights) if w == max(weights)]
    old = {partition(target(m)) for m in WIRES + PAIRS}
    checks = []
    for r in winners:
        generated = [partition(construct(r, calibration(target(m)))) for m in RESERVED]
        checks.append(dict(recipe=r, hits=performance(r, RESERVED),
                           novel=len(set(generated)-old)))
    # Both tasks share calibration outcomes. Change the reward on every
    # multi-wire input, outside the five calibration points.
    first = target(3)
    other = first ^ sum(1 << x for x in range(16) if x.bit_count() >= 2)
    return dict(library=lib, selection=dict(best=str(max(weights)), fixed=str(fixed),
                runner_up=str(max(w for w in weights if w < max(weights))),
                break_even=str(F(12, 96-lib['pair_total'])), winners=checks,
                shares=shares(weights, fixed, (0, 1, 10, 100, 500))),
                controls=dict(stable=[str(max(contest(0, 2))), str(fitness(64, lib['pair_total'], 0, 0))],
                              fee_seven=[str(max(contest(rate, 7))), str(fixed)],
                              saturated=[str(max(weights)), str(fitness(64, 96, rate, 0))],
                              indistinguishable=[first, other],
                              shifted_hits=hits(construct(winners[0], calibration(other)), other)))


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
