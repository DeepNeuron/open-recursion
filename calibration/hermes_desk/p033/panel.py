"""A four-to-two public vote. Only the four supporters' control varies."""
from dataclasses import asdict, dataclass
from itertools import product

from ..p021.protocol import digest

DOMAINS = ("healthcare", "trading", "construction")
# Four controller partitions, followed by the prices of AB, BC and CD.
# Repeated digits denote a common decision-specific controller.
CASES = {
    "branch": (("0123", "0012", "0011", "0110"), (1, 3, 4)),
    "reprice": (("0123", "0012", "0011", "0110"), (7, 1, 2)),
    "direct": (("0123", "0012", "0110", "0111"), (2, 3, 6)),
    "chain": (("0123", "0010", "0110", "0100"), (2, 5, 3)),
    "partial": (("0123", "0101", "0012", "0001"), (2, 1, 6)),
    "blind": (("0123", "0101", "0012", "0010"), (1, 2, 3)),
}
TESTS = "ABC"
# F all identifiable, P some, N none. Last unused check is forced if needed.
PLANS = ("N",) + tuple("".join(p) for p in product("FP", TESTS, TESTS, TESTS)
                       if p[1] not in p[2:])


@dataclass(frozen=True)
class Menu:
    domain: str
    case: str
    worlds: tuple
    tests: tuple
    prices: tuple
    signals: tuple
    labels: tuple


def menu(domain, case):
    roots, prices = CASES[case]
    # Paired tariff changes leave every nonprice field of the task unchanged.
    tag = "branch" if case == "reprice" else case

    def shuffle(seq):
        return sorted(seq, key=lambda i: digest(["p033", domain, tag, i]))

    worlds = tuple(shuffle(roots))
    order = shuffle(range(3))
    tests = tuple(("12", "23", "34")[i] for i in order)
    fees = tuple(prices[i] for i in order)
    signals = tuple("".join(str(int(w[i] == w[i+1])) for i in order) for w in worlds)
    labels = tuple("Y" if len(set(w)) >= 3 else "X" for w in worlds)
    return Menu(domain, case, worlds, tests, fees, signals, labels)


PANEL = tuple(menu(d, c) for d in DOMAINS for c in CASES)


def manifest():
    return [asdict(m) for m in PANEL]
