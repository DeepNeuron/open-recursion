"""Same-author attacks. Reverse graph search and explicit action strings."""
import unittest
from itertools import product
from fractions import Fraction as F
from hysteresis import Model, RAMP

Q = range(50, 101)
D = range(7)


def recoverable(model):
    # Least fixed point of "can ever act" over arbitrary quality schedules.
    edges = {d: [model.step(d, q) for q in Q] for d in D}
    good = set()
    while True:
        new = {d for d in D if any(move or dst in good for move, dst in edges[d])}
        if new == good:
            return good
        good = new


def brute(d, q, floor, n):
    # Enumerate without the transition/payoff functions or Bellman recursion.
    best = 0
    for seq in product((False, True), repeat=n):
        ready, total = 6-d, 0
        for act in seq:
            if act:
                if floor and ready == 0:
                    break
                total += q - 90 + 5*ready
                ready = min(ready+1, 6)
            else:
                ready = max(ready-1, 0)
        else:
            best = max(best, total)
    return best


class Attacks(unittest.TestCase):
    def test_basins_and_reachability(self):
        for a, b, floor in product(range(6), range(5), (False, True)):
            model = Model(a, b, floor)
            good = recoverable(model)
            for d in D:
                cutoff = 60 + (a+b)*d if not floor or d < 6 else 101
                self.assertEqual(d in good, cutoff <= 100)
                for q in Q:
                    x = d
                    for _ in range(6):
                        move, x = model.step(x, q)
                        self.assertEqual(move, q >= cutoff)
                    self.assertEqual(x, 0 if q >= cutoff else 6)
                    measured = next((i for i in range(d+1) if model.step(d-i, q)[0]), None)
                    self.assertEqual(model.repair(d, q), measured)

    def test_all_plans(self):
        for floor, d, q, n in product((False, True), D, Q, range(7)):
            self.assertEqual(Model(floor=floor).plan(d, q, n), brute(d, q, floor, n))

    def test_sweeps(self):
        for model, onset, width in [(Model(0), 60, 0), (Model(), 90, 30),
                                    (Model(5, F(5, 3)), 100, 40),
                                    (Model(5, 2), 101, 41), (Model(floor=True), 101, 41)]:
            down, up = model.sweep()
            self.assertEqual([q for q in Q if down[q]], list(range(60, 101)))
            self.assertEqual([q for q in Q if up[q]], list(range(onset, 101)))
            self.assertEqual(sum(down[q] != up[q] for q in Q), width)

    def test_improving_and_rescue(self):
        m = Model(5, 2)
        d = 0
        for q in RAMP:
            move, d = m.step(d, q)
            self.assertFalse(move)
        self.assertEqual(d, 6)
        for _ in range(1000):
            self.assertEqual(m.step(6, 100), (False, 6))
        self.assertEqual(m.payoff(6, 100), 10)
        self.assertEqual(Model().step(6, 100), (True, 5))
        self.assertEqual((m.repair(6, 100), m.repair(6, 80)), (1, 4))
        self.assertEqual(Model(floor=True).plan(6, 100, 6), 0)
        self.assertEqual([m.plan(6, 80, n) for n in (5, 6)], [0, 15])

    def test_observational_equivalence(self):
        cautious, constrained = Model(5, 2), Model(floor=True)
        self.assertEqual(cautious.sweep(), constrained.sweep())
        self.assertEqual(Model().step(6, 100), (True, 5))
        self.assertEqual(constrained.step(6, 100), (False, 6))
        self.assertEqual(constrained.step(5, 100), (True, 4))
        for m in (cautious, Model(5, 2, True)):
            d = 0
            for q in RAMP:
                act, d = m.step(d, q)
                self.assertFalse(act)
        self.assertEqual(Model().step(0, 59), (False, 1))
        self.assertEqual(Model().step(1, 80), (True, 0))

    def test_rare_external_repair(self):
        for m in (Model(5, 2), Model(floor=True)):
            mass = {6: F(1)}
            for _ in range(100):
                updated = {}
                for d, w in mass.items():
                    for grant, prob in ((1, F(1, 100)), (0, F(99, 100))):
                        _, nxt = m.step(max(0, d-grant), 100)
                        updated[nxt] = updated.get(nxt, 0) + w*prob
                mass = updated
            self.assertEqual(sum(mass.values()), 1)
            self.assertEqual(mass[6], F(99, 100)**100)

    def test_timing(self):
        m = Model(5, 2)
        d = 0
        for q in RAMP[:-2]:
            _, d = m.step(d, q)
        self.assertEqual(d, 5)
        self.assertEqual(m.step(d, 100), (True, 4))
        self.assertEqual(m.step(d, 95), (True, 4))
        self.assertEqual(m.step(d, 94), (False, 6))

    def test_reject_outside_domain(self):
        for d, q in [(-1, 80), (7, 100), (6, 102), (0, 80.0), (1, 49)]:
            with self.assertRaises(ValueError):
                Model().step(d, q)
        for args in [(-1,), (5, -2), (5, 2, 1)]:
            with self.assertRaises(ValueError):
                Model(*args)


if __name__ == "__main__":
    unittest.main()
