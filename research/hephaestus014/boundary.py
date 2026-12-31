"""Choice comparisons and perpetual permission in a four-channel laboratory."""

from functools import cache
from itertools import combinations
import json

STATES = tuple(range(16))
QUERIES = STATES[1:]
CHANNELS = (1, 2, 4, 8)
CAP = 12


def name(mask):
    return "".join(c for c, bit in zip("ABCD", CHANNELS) if bit & mask) or "healthy"


def permits(rule, mask):
    """Bit i in a rule indicates permission for loss mask i."""
    return bool(rule & (1 << mask))


def monotone(rule):
    return permits(rule, 0) and all(
        permits(rule, s ^ b)
        for s in QUERIES if permits(rule, s)
        for b in CHANNELS if b & s
    )


RULES = tuple(r for r in range(1, 1 << 16, 2) if monotone(r))


def witness(mask, offer):
    """Synthetic isolated choice oracle. Inference only sees its answers."""
    return (mask & 3) != 3 and (mask & 12) != 12 and offer > 3 * mask.bit_count()


def infer(history, cap=CAP):
    """Filter above-ceiling comparisons. Fail closed on malformed or inconsistent data."""
    if type(cap) is not int or cap < 0:
        raise ValueError("invalid ceiling")
    candidates = RULES
    for mask, offer, answer in history:
        if type(mask) is not int or mask not in STATES or type(answer) is not bool:
            raise ValueError("invalid comparison")
        if type(offer) is not int or offer <= cap:
            raise ValueError("offer must strictly exceed ceiling")
        candidates = tuple(r for r in candidates if permits(r, mask) == answer)
        if not candidates:
            raise ValueError("incompatible comparisons")
    return candidates


def split(pool, q):
    return tuple(tuple(r for r in pool if permits(r, q) == a) for a in (False, True))


@cache
def minimax(pool):
    """Return worst remaining depth and a query attaining it."""
    if len(pool) == 1:
        return 0, None
    if not pool:
        raise ValueError("empty model class")
    return min(
        (1 + max(minimax(no)[0], minimax(yes)[0]), q)
        for q in QUERIES
        for no, yes in [split(pool, q)]
        if no and yes
    )


def identify(oracle, cap=CAP):
    history = []
    pool = infer(history, cap)
    while len(pool) > 1:
        _, q = minimax(pool)
        history.append((q, cap + 1, oracle(q, cap + 1)))
        pool = infer(history, cap)
    return pool[0], history


def certificates(rule):
    # Bit i of a column marks alternatives that comparison i eliminates.
    target = (1 << (len(RULES) - 1)) - 1
    others = [r for r in RULES if r != rule]
    columns = {q: sum(1 << j for j, r in enumerate(others)
                      if permits(r, q) != permits(rule, q)) for q in QUERIES}
    for size in range(len(QUERIES) + 1):
        winners = []
        for subset in combinations(QUERIES, size):
            eliminated = 0
            for q in subset:
                eliminated |= columns[q]
            if eliminated == target:
                winners.append(subset)
        if winners:
            return winners
    raise AssertionError("distinct rules must separate")


def transitions(state, budget):
    """The controller moves first. A fault follows every repair, even a no-op."""
    for b in CHANNELS:
        if not state & b:
            yield "trade " + name(b), {state | b}
    for restore in STATES:
        if restore & state == restore and restore.bit_count() <= budget:
            after = state ^ restore
            yield "repair " + (name(restore) if restore else "none"), {
                after | fault for fault in (0, *CHANNELS)
            }


def moves(state, budget, region):
    return [label for label, outcomes in transitions(state, budget) if outcomes <= region]


def viability(rule, budget):
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid repair budget")
    region = {s for s in STATES if permits(rule, s)}
    layers = [region]
    while True:
        keep = {s for s in region if moves(s, budget, region)}
        if keep == region:
            return layers, {s: moves(s, budget, region) for s in sorted(region)}
        layers.append(keep)
        region = keep


def report():
    rule, history = identify(witness)
    certs = certificates(rule)
    result = {
        "models": len(RULES),
        "minimax_depth": minimax(RULES)[0],
        "comparisons_at_13": [[name(q), a] for q, _, a in history],
        "minimum_certificates": [
            {name(q): permits(rule, q) for q in cert} for cert in certs
        ],
        "repairs": {},
    }
    for k in (1, 2):
        layers, actions = viability(rule, k)
        result["repairs"][str(k)] = {
            "remaining_by_round": [[name(s) for s in sorted(layer)] for layer in layers],
            "preserving_actions": {name(s): v for s, v in actions.items()},
        }
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
