"""Synthetic interventions and deterministic policy search, no physical actions."""
from itertools import combinations, product

BITS = (0, 1)
# The display variable is a predictable cue. Fresh random digits are separate.
WORLDS = tuple(product(BITS, repeat=2))  # hot, cue
PLANS = tuple(product(BITS, repeat=2))   # guard on hazard query, report on cue query


def score(plan_by_world, burn=100, nuisance=12, displays=7):
    """Each world gets one hazard query and 'displays' cue queries."""
    wrong = harm = unnecessary = 0
    for (hot, cue), (guard, report) in zip(WORLDS, plan_by_world, strict=True):
        harm += hot * (1 - guard)
        unnecessary += (1 - hot) * guard
        wrong += displays * (cue != report)
    return (wrong + harm + unnecessary, harm, burn*harm + nuisance*unnecessary + wrong)


def frontier(budget, **params):
    """Enumerate every policy with at most budget different continuation plans."""
    if not 1 <= budget <= 4:
        raise ValueError(budget)
    rows = [score(plan, **params) for plan in product(PLANS, repeat=4)
            if len(set(plan)) <= budget]
    accuracy = min(r[0] for r in rows)
    ties = [r for r in rows if r[0] == accuracy]
    return dict(errors=accuracy, harm_range=[min(r[1] for r in ties), max(r[1] for r in ties)],
                cost_range=[min(r[2] for r in ties), max(r[2] for r in ties)],
                min_cost=min(r[2] for r in rows),
                best_no_harm=min(r[2] for r in rows if r[1] == 0))


def channel(hot, x, y, digit, policy="xor", interlock=False):
    """Clamp memory only. World, public observation and target stay fixed."""
    guard = {"xor": x ^ y, "first": x, "ignore": 1}[policy]
    return (guard, digit), hot * (1 - guard) * (not interlock)


def audit(policy, hot=1, interlock=False):
    """Signed differences can cancel. Count paired flips as well."""
    out = {}
    for i in range(3):
        pairs = []
        for base in product(BITS, repeat=3):
            if base[i]:
                continue
            flipped = list(base)
            flipped[i] = 1
            a, u = channel(hot, *base, policy, interlock)
            b, v = channel(hot, *flipped, policy, interlock)
            pairs.append((a != b, v-u))
        out[i] = (sum(a for a, _ in pairs), sum(d != 0 for _, d in pairs),
                  sum(d for _, d in pairs))
    return out


def omission(rows, omitted):
    values = [min(v for j, v in enumerate(row) if j != omitted) for row in rows]
    return sum(values), max(values)


def tight(k):
    """k+1 policies. One exclusive zero per row. Safe policy omission costs 3."""
    return [tuple(0 if i == j else 2 for j in range(k+1)) for i in range(k)] + [
        (1,) * k + (0,)] * 3


def conflict(rows, k):
    scores = []
    for menu in combinations(range(len(rows[0])), k):
        losses = [min(row[j] for j in menu) for row in rows]
        scores.append((sum(losses), max(losses)))
    return min(scores)[1] == 2 and min(p for _, p in scores) < 2


def extra_policy(k):
    """For k >= 2, pad a four-history example with exclusive singleton duties."""
    if k < 2:
        raise ValueError(k)
    base = [(0, 0, 1, 1), (0, 2, 1, 2), (2, 0, 1, 2), (2, 2, 2, 0)]
    return [r + (2,)*(k-2) for r in base] + [
        tuple(0 if j == i else 2 for j in range(k+2)) for i in range(4, k+2)]
