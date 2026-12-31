"""Pulse-and-route calibration. Python 3.10+, no network or external packages."""

from dataclasses import dataclass
from itertools import combinations, permutations, product

PORTS = "ABCD"
LINKS = ("none", *map("".join, combinations(PORTS, 2)))
SCENARIOS = tuple(product(LINKS, range(4)))


@dataclass(frozen=True)
class Probe:
    """Route[i] names the reader for port i. Pulses reset between rounds."""

    pulse: str
    route: tuple[int, ...]

    def __post_init__(self):
        if not isinstance(self.pulse, str) or any(s not in PORTS for s in self.pulse):
            raise ValueError("unknown port")
        if len(set(self.pulse)) != len(self.pulse):
            raise ValueError("duplicate port")
        if (
            len(self.route) != 4
            or any(type(r) is not int for r in self.route)
            or set(self.route) != set(range(4))
        ):
            raise ValueError("each reader must occur exactly once")

    def residual(self, link: str) -> int:
        """Compare the honest signal with the known commanded baseline."""
        if link not in LINKS:
            raise ValueError("unknown link")
        if link == "none":
            return 0
        a, b = link
        if (a in self.pulse) == (b in self.pulse):
            return 0
        extra = b if a in self.pulse else a
        return 1 << self.route[PORTS.index(extra)]


FIRST = (
    Probe("AB", (0, 1, 2, 3)),
    Probe("AC", (0, 1, 3, 2)),
    Probe("BC", (3, 0, 2, 1)),
)
FIXED = (
    Probe("AB", (1, 2, 3, 0)),
    Probe("AC", (1, 3, 2, 0)),
    Probe("AD", (0, 2, 1, 3)),
    Probe("AB", (1, 2, 0, 3)),
    Probe("BD", (1, 0, 2, 3)),
)


def followup(prefix: tuple[int, ...]) -> Probe:
    """One optimal final probe. Only called after three valid observations."""
    if prefix in ((8, 4, 2), (4, 2, 8)):
        return Probe("AD", (1, 0, 2, 3))
    if prefix in ((0, 0, 2), (0, 0, 8)):
        return Probe("AD", (1, 2, 0, 3))
    if prefix in ((0, 2, 0), (0, 4, 0), (12, 0, 0), (0, 4, 8)):
        return Probe("BD", (0, 1, 3, 2))
    return Probe("CD", (1, 0, 2, 3))


def remaining(history: tuple[int, ...]):
    """Return (link, possibly faulty reader) hypotheses, keeping identity fixed."""
    if len(history) > 4 or any(type(x) is not int or x < 0 or x > 15 for x in history):
        raise ValueError("expected at most four residual masks in 0..15")
    probes = FIRST if len(history) < 4 else (*FIRST, followup(history[:3]))
    return tuple(
        (link, reader)
        for link, reader in SCENARIOS
        if all(
            (q.residual(link) ^ signal) in (0, 1 << reader)
            for q, signal in zip(probes, history)
        )
    )


def plan(history: tuple[int, ...] = ()):
    """Return the next probe, a unique topology, or 'inconsistent'."""
    candidates = {link for link, _ in remaining(history)}
    if not candidates:
        return "inconsistent"
    if len(candidates) == 1:
        return candidates.pop()
    if len(history) < 3:
        return FIRST[len(history)]
    if len(history) == 3:
        return followup(history)
    raise AssertionError("reachable four-round ambiguity")


def invent(history: tuple[int, ...]) -> Probe | None:
    """Search for a single decisive experiment without using the followup table."""
    live = remaining(history)
    if len({link for link, _ in live}) < 2:
        return None
    for size in (2, 1, 3, 0, 4):
        for pulse in combinations(PORTS, size):
            for route in permutations(range(4)):
                q = Probe("".join(pulse), route)
                outputs = {}
                for link, r in live:
                    y = q.residual(link)
                    if any(
                        outputs.setdefault(z, link) != link for z in (y, y ^ (1 << r))
                    ):
                        break
                else:
                    return q
    return None
