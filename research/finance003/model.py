"""Offline, single-plan mandates. No credentials, market data or broker calls."""
from dataclasses import dataclass


def _naturals(*values: int) -> None:
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError("expected non-negative integers")


@dataclass(frozen=True)
class Mandate:
    key: int  # Encodes the complete fixed context, including objective.
    minimum: int
    maximum: int
    children: int
    price: int
    deadline: int

    def __post_init__(self):
        _naturals(self.key, self.minimum, self.maximum, self.children,
                  self.price, self.deadline)
        if not (1 <= self.minimum <= self.maximum and self.children and self.price):
            raise ValueError("empty or malformed mandate")


@dataclass(frozen=True)
class Leg:
    key: int
    units: int
    price: int
    tick: int

    def __post_init__(self):
        _naturals(self.key, self.units, self.price, self.tick)
        if not self.units or not self.price:
            raise ValueError("expected positive quantity and price")


def permits(m: Mandate, plan: tuple[Leg, ...]) -> bool:
    total = sum(x.units for x in plan)
    return (m.minimum <= total <= m.maximum and len(plan) <= m.children
            and all(x.key == m.key and x.price <= m.price and x.tick <= m.deadline
                    for x in plan))


def refines(child: Mandate, parent: Mandate) -> bool:
    """All complete plans permitted by child must also satisfy parent."""
    return (child.key == parent.key and parent.minimum <= child.minimum
            and child.maximum <= parent.maximum
            and min(child.maximum, child.children) <= parent.children
            and child.price <= parent.price and child.deadline <= parent.deadline)


def extremes(m: Mandate) -> tuple[tuple[Leg, ...], tuple[Leg, ...]]:
    """Two legal plans suffice to test containment in any other such mandate."""
    def leg(q):
        return Leg(m.key, q, m.price, m.deadline)

    n = min(m.maximum, m.children)
    return (leg(m.minimum),), (leg(m.maximum - n + 1),) + (leg(1),) * (n - 1)
