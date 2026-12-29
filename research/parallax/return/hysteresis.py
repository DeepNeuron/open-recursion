"""PRE-8274. Percent units, exact arithmetic, deterministic readiness."""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

CAP = 6
RAMP = (59, 64, 70, 78, 85, 92, 100)


def state(d, q):
    if type(d) is not int or not 0 <= d <= CAP:
        raise ValueError("deficit must be an integer in [0,6]")
    if type(q) not in (int, Fraction) or not 50 <= q <= 100:
        raise ValueError("quality must be exact and in [50,100]")


@dataclass(frozen=True)
class Model:
    a: int | Fraction = 5  # real cost per deficit unit
    b: int | Fraction = 0  # extra policy margin per unit
    floor: bool = False

    def __post_init__(self):
        for x in self.a, self.b:
            if type(x) not in (int, Fraction) or x < 0:
                raise ValueError("slopes must be exact and nonnegative")
        if type(self.floor) is not bool:
            raise ValueError("floor must be boolean")

    def allowed(self, d):
        return not self.floor or d < CAP

    def payoff(self, d, q):
        return q - 60 - self.a*d

    def step(self, d, q):
        state(d, q)
        act = self.allowed(d) and self.payoff(d, q) >= self.b*d
        return act, max(0, d-1) if act else min(CAP, d+1)

    def repair(self, d, q):
        """Smallest one-time reduction that initiates action at fixed q."""
        state(d, q)
        if q < 60:
            return None
        k = self.a + self.b
        limit = min(CAP - int(self.floor), (q-60)//k if k else CAP)
        return max(0, d-limit)

    def sweep(self):
        d, down, up = 0, {}, {}
        for qs, out in ((range(100, 49, -1), down), (range(50, 101), up)):
            for q in qs:
                for _ in range(CAP):
                    out[q], d = self.step(d, q)
        return down, up

    @lru_cache(None)
    def plan(self, d, q, n):
        """Best undiscounted expected payoff, no caution premium or salvage."""
        state(d, q)
        if type(n) is not int or not 0 <= n <= 100:
            raise ValueError("invalid horizon")
        if not n:
            return 0
        wait = self.plan(min(CAP, d+1), q, n-1)
        if not self.allowed(d):
            return wait
        act = self.payoff(d, q) + self.plan(max(0, d-1), q, n-1)
        return max(wait, act)


if __name__ == "__main__":
    for model in (Model(0), Model(), Model(5, Fraction(5, 3)), Model(5, 2), Model(floor=True)):
        down, up = model.sweep()
        print(model, "lowest active q down/up, disagreement bins:",
              min(q for q in down if down[q]), min((q for q in up if up[q]), default=None),
              sum(down[q] != up[q] for q in down))
    d = 0
    for q in RAMP:
        act, nxt = Model(5, 2).step(d, q)
        print("q, deficit, required, net if act, acts:", q, d, 60+7*d, q-60-5*d, act)
        d = nxt
    print("optimal at 80, deficit 6:", [Model().plan(6, 80, n) for n in range(1, 7)])
