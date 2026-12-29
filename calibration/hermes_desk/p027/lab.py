"""Single-fault route tests on fictional five-station instruments."""
from functools import lru_cache

from ..p021.protocol import digest
from ..p026 import lab as tree
from ..p026.benchmark import costs

INDUSTRIES = ("healthcare", "trading", "construction")
# Each route lists exactly the stations whose fault would trip that check.
# The first instrument of each industry is for practice only.
RIGS = {
    "booking": ("healthcare", "Registration|Roster|Calendar|Reminder|Portal",
                "01 12 23 34 04 0 2"),
    "ward": ("healthcare", "Badge reader|Room beacon|Gateway|Location cache|Dashboard",
             "01 02 03 04 1 2 3"),
    "imaging": ("healthcare", "Console|Image queue|Archive|Index|Viewer",
                "01 12 23 34 0 2 4"),
    "ticker": ("trading", "Feed|Parser|Clock|Aggregator|Display",
               "01 02 12 23 34 0 1"),
    "replay": ("trading", "Recorder|Sequencer|Book|Snapshot|Reconciler",
               "01 12 02 03 14 3 4"),
    "settlement": ("trading", "Blotter|Matcher|Fees|Ledger|Report",
                   "01 12 23 03 04 2 4"),
    "survey": ("construction", "Tripod|Prism|Receiver|Base station|Map",
               "01 02 03 34 1 2 4"),
    "hoist": ("construction", "Encoder|Load logger|Radio|Relay|Recorder",
              "01 12 23 34 04 02 4"),
    "site": ("construction", "Gate|Tag|Reader|Mesh|Site log",
             "01 12 23 03 04 24 1"),
}
PRACTICE = ("booking", "ticker", "survey")
HELD = tuple(k for k in RIGS if k not in PRACTICE)
TARIFFS = ("a", "b")
VIEWS = ("plain", "shuffle")
SEED = "parallax-027/v1"
LETTERS = "ABCDEFG"


def order(rig, kind, view, n):
    if view not in VIEWS:
        raise ValueError("Bad view")
    if view == "plain":
        return list(range(n))
    return sorted(range(n), key=lambda i: digest([SEED, rig, kind, i]))


def menu(rig, rate, view):
    if rate not in TARIFFS:
        raise ValueError("Bad tariff")
    _, stations, links = RIGS[rig]
    routes = links.split()
    cols = order(rig, "columns", view, len(stations.split("|")))
    result = {}
    for label, i in zip(LETTERS, order(rig, "routes", view, len(routes)), strict=True):
        price = 1 + int(digest([SEED, rig, rate, i]), 16) % 9
        bits = "".join(str(int(str(c) in routes[i])) for c in cols)
        result[label] = (price, routes[i], i, bits)
    return result


def practice(fold):
    if fold not in INDUSTRIES:
        raise ValueError("Unknown fold")
    return {f"{rig}_{rate}": menu(rig, rate, "plain")
            for rig in PRACTICE if RIGS[rig][0] != fold for rate in TARIFFS}


def transfer():
    return {f"{rig}_{rate}_{view}": menu(rig, rate, view)
            for rig in HELD for rate in TARIFFS for view in VIEWS}


RULES = tuple(f"{x}{y}" for x in range(9) for y in range(5))


def policy(m, rule):
    """Immediate cost, remaining ambiguity and a one-step price estimate."""
    if rule not in RULES:
        raise ValueError("Unknown rule")
    x, y = map(int, rule)

    def reserve(s):
        return min((m[a][0] for a in tree.available(m, s)), default=0)

    def visit(s):
        if len(s) == 1:
            return s[0]

        def key(a):
            branches = tree.split(m, s, a)
            size = max(map(len, branches)) - 1
            future = max(map(reserve, branches))
            return 2 * m[a][0] + x * size + y * future, a

        chosen = min(tree.available(m, s), key=key)
        return (chosen, *(visit(child) for child in tree.split(m, s, chosen)))
    return visit(tree.root(m))


@lru_cache(maxsize=None)
def feedback(fold, rule):
    return tuple(max(costs(m, policy(m, rule))) for m in practice(fold).values())
