"""Finite, deterministic one-bit inheritance. All comparisons use integers."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple
import json

BITS = (0, 1)
WORLDS = tuple(product(BITS, repeat=2))  # location, answer
# Persistence probabilities in twentieths, cost in units of payoff.
CASES = dict(primary=(18, 10, 1), no_location=(10, 10, 1),
             alternating=(2, 10, 1), stable_answer=(18, 19, 1),
             expensive=(18, 10, 5))


class Row(NamedTuple):
    port: int | None
    prediction: tuple
    message: tuple

    def play(self, j, b):
        # Message index for a probe: 0 = truth 0, 1 = missed 1, 2 = hit 1.
        read = int(self.port == j and b == 1)
        return self.prediction[read], self.message[b+read]


ROWS = (tuple(Row(None, (guess,), u) for guess in BITS
              for u in product(BITS, repeat=2)) +
        tuple(Row(i, pred, u) for i in BITS for pred in product(BITS, repeat=2)
              for u in product(BITS, repeat=3)))
RULES = tuple(product(ROWS, repeat=2))
# Encode the rule's eight (decision, world) outcomes once.
STEPS = {r: tuple((4*r.play(j, b)[1], 8 + 8*(r.play(j, b)[0] == b))
                  for j, b in WORLDS) for r in ROWS}


def transitions(p, q):
    return tuple(tuple((p if i == j else 20-p)*(q if a == b else 20-q)
                       for j, b in WORLDS) for i, a in WORLDS)


def total(rule, trans, cost, horizon):
    """Backward value iteration. Denominator is 4 * 400**(horizon-1)."""
    values, unit = [0]*8, 1
    steps = tuple((offset, reward - cost*(r.port is not None))
                  for r in rule for offset, reward in STEPS[r])
    for t in range(horizon):
        if t:
            unit *= 400
            ev = []
            for offset in (0, 4):
                a, b, c, d = values[offset:offset+4]
                ev.extend(a*u + b*v + c*w + d*z for u, v, w, z in trans)
        else:
            ev = [0]*8
        values = [unit*reward + ev[j%4+offset]
                  for j, (offset, reward) in enumerate(steps)]
    return sum(values[:4])


def score(rule, p, q, cost, horizon=8):
    return F(total(rule, transitions(p, q), cost, horizon), 4*400**(horizon-1))


def no_feedback(rule):
    return all(r.message[0] == r.message[1] for r in rule)


def track(first=0, switch=False):
    # Incoming bit is interpreted as an instruction on which port to try.
    # After a positive truth, use readout to infer the live port.
    return tuple(Row(first ^ i, BITS, (i ^ switch, i ^ 1 ^ switch, i ^ switch))
                 for i in BITS)


def share(totals, group, rounds):
    # Normalize after each round, equivalently power each initial weight.
    def mass(xs):
        return sum(freq * x**rounds for x, freq in Counter(xs).items())
    return F(mass(totals[i] for i in group), mass(totals))


def evaluate(p, q, cost, horizon=8):
    if any(type(i) is not int or not 0 <= i <= 20 for i in (p, q)) or (
            type(cost) is not int or not 0 <= cost < 8 or
            type(horizon) is not int or horizon <= 0):
        raise ValueError("invalid probabilities, cost or horizon")
    matrix = transitions(p, q)
    values = [total(r, matrix, cost, horizon) for r in RULES]
    best = max(values)
    winners = [i for i, v in enumerate(values) if v == best]
    scale = 4*400**(horizon-1)

    def maximum(condition):
        return str(F(max(v for v, r in zip(values, RULES) if condition(r)), scale))

    def describe(i):
        return [dict(port=r.port, prediction=r.prediction, message=r.message) for r in RULES[i]]

    result = dict(p=str(F(p, 20)), q=str(F(q, 20)), cost=cost, horizon=horizon,
                  best=str(F(best, scale)), winners=len(winners),
                  winner_indices=winners, example=describe(winners[0]),
                  runner_up=str(F(max(v for v in values if v < best), scale)),
                  no_message=maximum(lambda r: r[0] == r[1]),
                  no_probe=maximum(lambda r: all(a.port is None for a in r)),
                  no_feedback=maximum(no_feedback),
                  channel_tracking=str(score(track(), p, q, cost, horizon)),
                  copy_answer=str(score((Row(None, (0,), BITS), Row(None, (1,), BITS)),
                                        p, q, cost, horizon)),
                  all_track=all(RULES[i] in (track(0), track(1)) for i in winners),
                  best_share={str(t): float(share(values, winners, t))
                              for t in (0, 1, 10, 100, 500)})
    return result


def report():
    return dict(rows=len(ROWS), rules=len(RULES),
                cases={k: evaluate(*v) for k, v in CASES.items()})


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
