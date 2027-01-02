"""Scoring and controls. The planner never imports this module."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import json

from .design import readout
from .machines import COLORS, ROWS, machine


PAIRS = tuple(product(range(3), repeat=2))
CROSS = frozenset((i, j) for i, j in PAIRS if i != j)
TICKETS = [(i, j, 16-i-j) for i in range(17) for j in range(17-i)]


def support(controls, word):
    """Independent forward replay, one actual microstate at a time."""
    result = set()
    for start, color in enumerate(COLORS):
        state = start
        for key in word:
            state = controls[key][state]
        result.add((color, COLORS[state]))
    return result


def forward(controls, cost, limit):
    """Refute cheaper suites by testing all cuts of all shorter strings."""
    seen = {}
    shortest = None
    for length in range(1, limit+1):
        for chars in product("AB", repeat=length):
            word = "".join(chars)
            seen[word] = support(controls, word)
            if shortest is None and not (seen[word] & CROSS):
                shortest = word
    count = 0
    for word in seen:
        if len(word) >= cost:
            continue
        for segments in range(1, len(word)+1):
            for cuts in combinations(range(1, len(word)), segments-1):
                count += 1
                starts = (0,) + cuts
                ends = cuts + (len(word),)
                kept = CROSS.intersection(*(seen[word[a:b]] for a, b in zip(starts, ends)))
                if not kept:
                    raise AssertionError(("cheaper suite", word, cuts))
    return count, shortest


def raw_law(left, right):
    return tuple(x*y for x in left for y in right)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def challenge(plan, decoder):
    """Replay synthesized scores on raw outcome weights, including allowed rows."""
    controls = machine(plan["seed"])
    suite = plan["suite"]
    cost = sum(map(len, suite))
    assert cost == plan["cost"] and suite and all(suite)
    assert all(len(support(controls, w)) == 9 for w in controls)
    count, shortest = forward(controls, cost, len(plan["single"]))
    assert shortest and len(shortest) == len(plan["single"])
    assert not CROSS.intersection(support(controls, plan["single"]))
    combined = [0]*16
    covered = set()
    can_switch = True
    rows_tested = 0
    escapes = {}
    for word in suite:
        possible = support(controls, word)
        assert set(PAIRS) - possible <= CROSS
        mask = plan["masks"][word]
        score = readout(mask, decoder)
        for k, (i, j) in enumerate(PAIRS):
            missing = (i, j) not in possible
            assert bool(mask & (1 << k)) == missing
            mean = dot(raw_law(ROWS[i], ROWS[j]), score)
            assert mean == 256*missing
            rows_tested += 1
            if missing:
                covered.add((i, j))
        can_switch &= bool(possible & CROSS)
        if possible & CROSS:
            escapes[word] = min(possible & CROSS)
        combined = [x+y for x, y in zip(combined, score)]
    assert covered == CROSS and plan["excluded"] == 238
    exposed = 0
    smallest = None
    for tickets in TICKETS:
        # Construct the unlisted pair law in raw symbol space. No use of
        # the masks or the inverse in generating the rival responses.
        row = tuple(dot(col, tickets) for col in zip(*ROWS))
        gain = Fraction(dot(raw_law(row, row), combined), 256**2)
        assert (gain > 0) == (max(tickets) < 16)
        if gain > 0:
            exposed += 1
            smallest = min(smallest, gain) if smallest is not None else gain
    return dict(cheaper_replays=count, pair_checks=rows_tested, exposures=exposed,
                min_total_gain=str(smallest), single_cost=len(shortest), cost=cost,
                words=len(suite), adaptive_escape=can_switch, escapes=escapes)


def report():
    locked = json.loads(Path(__file__).with_name("plans.json").read_text())
    checks = [challenge(p, locked["decoder"]) for p in locked["plans"]]
    return {
        "machines": len(checks),
        "budgets": dict(sorted(Counter(x["cost"] for x in checks).items())),
        "cheaper_suites_checked": sum(x["cheaper_replays"] for x in checks),
        "raw_transition_checks": sum(x["pair_checks"] for x in checks),
        "redraw_checks": len(checks)*len(TICKETS),
        "positive_redraws": sum(x["exposures"] for x in checks),
        "word_dependent_escapes": sum(x["adaptive_escape"] for x in checks),
        # Reprice the frozen designs only. Do not silently reoptimize them.
        "strict_savings_at_overhead": {
            t: sum(x["cost"]+x["words"]*t < x["single_cost"]+t for x in checks)
            for t in range(5)},
        "examples": {i: checks[i] for i in (0, 2, 30)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
