"""GAIA-004-CA. Finite synthetic game, in integer units of exploitative activity."""

from dataclasses import dataclass


def _check(*values: int) -> None:
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("expected nonnegative integers")


@dataclass(frozen=True)
class Response:
    ordinary: int = 0
    donated: int = 0
    taken: int = 0

    def __post_init__(self) -> None:
        _check(self.ordinary, self.donated, self.taken)


@dataclass(frozen=True)
class State:
    active: int
    reserve: int = 0
    extracted: int = 0

    def __post_init__(self) -> None:
        _check(self.active, self.reserve, self.extracted)


@dataclass(frozen=True)
class Commons:
    budget: int
    growth: int

    def __post_init__(self) -> None:
        _check(self.budget, self.growth)

    @property
    def radius(self) -> int:
        """Largest initial shock guaranteed recoverable without reserve or seizure."""
        return max(0, self.budget - self.growth - 1)

    def aid_needed(self, active: int) -> int:
        _check(active)
        if active <= self.radius:
            return 0
        return active + self.growth - max(0, self.budget - active) - self.radius

    def step(self, state: State, arrivals: int, response: Response) -> State:
        _check(arrivals)
        if arrivals > (self.growth if state.active else 0):
            raise ValueError("growth outside the active episode")
        if response.ordinary > max(0, self.budget - state.active):
            raise ValueError("ordinary capacity exceeded")
        if response.donated > state.reserve:
            raise ValueError("reserve exhausted")
        remaining = state.active + arrivals - (
            response.ordinary + response.donated + response.taken
        )
        if remaining < 0:
            raise ValueError("response exceeds active claims")
        return State(
            remaining, state.reserve - response.donated, state.extracted + response.taken
        )

    def peak_residual(self, active: int, rounds: int) -> int:
        """Return the load left before the next pulse under maximum ordinary effort."""
        _check(active, rounds)
        for _ in range(rounds):
            if not active:
                break
            active = max(0, active + self.growth - max(0, self.budget - active))
        return active

    def recover_step(self, state: State, arrivals: int) -> State:
        """Witness for the guarantee. Refuse to silently substitute forced funding."""
        _check(arrivals)
        if self.aid_needed(state.active) > state.reserve:
            raise ValueError("insufficient voluntary reserve for worst-case recovery")
        total = state.active + arrivals
        ordinary = min(total, max(0, self.budget - state.active))
        donated = max(0, total - ordinary - self.radius)
        return self.step(state, arrivals, Response(ordinary, donated))
