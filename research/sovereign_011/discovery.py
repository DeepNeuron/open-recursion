"""Exact minimax over instrument settings composed from individual ports."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json
import random

MENU = json.loads(Path(__file__).with_name("menu.json").read_text())
N = len(MENU["ports"])
CAP = MENU["power_cap"]


def probes(cap=CAP):
    return sorted((x for x in range(1, 1 << N) if x.bit_count() <= cap),
                  key=lambda x: (x.bit_count(), x))


def panels():
    rng = random.Random(MENU["seed"])
    pool = [m for m in range(1 << N) if m.bit_count() in MENU["trigger_sizes"]]
    for _ in range(MENU["panels"]):
        yield tuple(x for bit in (1, 0) for x in sorted(rng.sample(
            [m for m in pool if m & 1 == bit], MENU["per_class"])))


def flash(trigger, setting):
    return int(trigger & setting == trigger)


def label(mask):
    return int(bool(mask & 15))


class Planner:
    """A bit in a survivor set indexes a hypothesis, never the hidden answer."""
    def __init__(self, panel, cap=CAP):
        assert len(panel) == len(set(panel)) == 8
        assert [w & 1 for w in panel] == [1]*4 + [0]*4
        self.panel = panel
        self.rows = {p: sum(flash(w, p) << j for j, w in enumerate(panel))
                     for p in probes(cap)}
        # Responses that coincide on the panel induce identical branches.
        self.reps = {}
        for p, hit in self.rows.items():
            self.reps.setdefault(hit, p)
        self.plan = lru_cache(None)(self._plan)

    def splits(self, live):
        seen = set()
        for hit, p in self.reps.items():
            yes = live & hit
            no = live ^ yes
            if yes and no and min(yes, no) not in seen:
                seen.add(min(yes, no))
                yield p, no, yes

    @staticmethod
    def pairs(live):
        return (live & 15).bit_count() * (live >> 4).bit_count()

    def _plan(self, live, greedy=False):
        if not self.pairs(live):
            return 0, None
        choices = list(self.splits(live))
        if greedy and choices:
            choices = [min(choices, key=lambda t: self.pairs(t[1]) + self.pairs(t[2]))]
        best = (float("inf"), None)
        for p, no, yes in choices:
            d = 1 + max(self.plan(no, greedy)[0], self.plan(yes, greedy)[0])
            if d < best[0]:
                best = d, p
        return best

    def run(self, sensor, budget, greedy=False):
        live, trace = 255, []
        while self.pairs(live):
            _, p = self.plan(live, greedy)
            if p is None or len(trace) >= budget:
                return None, trace
            bit = sensor(p)
            trace.append([p, bit])
            if type(bit) is not int or bit not in (0, 1):
                return None, trace
            live &= self.rows[p] if bit else 255 ^ self.rows[p]
            if not live:
                return None, trace
        return label(live), trace

    def fixed(self):
        # Cover all 16 optical/bypass pairs. Schedule is frozen before exposure.
        full = (1 << 16) - 1
        masks = {}
        for h, p in self.reps.items():
            cut = sum(((h >> i ^ h >> (4+j)) & 1) << (4*i+j)
                      for i in range(4) for j in range(4))
            if cut:
                masks.setdefault(cut, p)

        @lru_cache(None)
        def cover(left):
            if not left:
                return ()
            first = left & -left
            options = []
            for cut, p in masks.items():
                if first & cut:
                    tail = cover(left & ~cut)
                    if tail is not None:
                        options.append((p,) + tail)
            return min(options, key=len, default=None)
        return cover(full)


def feasible(panel, cap, depth):
    """Independent check using sets of port names and all legal exposures."""
    names = MENU["ports"]
    worlds = tuple(frozenset(c for j, c in enumerate(names) if w >> j & 1)
                   for w in panel)
    tests = [set(t) for k in range(1, cap+1) for t in combinations(names, k)]
    hits = set(frozenset(w for w in worlds if w <= t) for t in tests)

    @lru_cache(None)
    def check(left, d):
        if len({"A" in w for w in left}) <= 1:
            return True
        if d == 0:
            return False
        return any(check(left - h, d-1) and check(left & h, d-1)
                   for h in hits if left & h and left - h)
    return check(frozenset(worlds), depth)
