"""Exact two-mode audit. Values are synthetic tables, not observations."""

from collections import Counter
from dataclasses import dataclass
from itertools import product
import json


BITS = (0, 1)
POLICIES = tuple(product(BITS, repeat=2))


@dataclass(frozen=True)
class Game:
    safe: frozenset[int]
    # Indexed by mode then offer. None means a nonproductive exchange.
    # Each pair gives the next modes under the two possible disturbances.
    rows: tuple[tuple[tuple[int, int] | None, ...], ...]


def decode(safe, working, table):
    rows = []
    for mode in BITS:
        row = []
        for offer in BITS:
            i = 2 * mode + offer
            outcomes = tuple((table >> (2 * i + d)) & 1 for d in BITS)
            row.append(outcomes if (working >> i) & 1 else None)
        rows.append(tuple(row))
    return Game(frozenset(m for m in BITS if (safe >> m) & 1), tuple(rows))


def step(game, target, *, foresight=False):
    """The standard test chooses one working offer before either shock."""
    winning = set()
    for mode in game.safe:
        actions = [pair for pair in game.rows[mode] if pair is not None]
        if foresight:
            ok = all(any(pair[d] in target for pair in actions) for d in BITS)
        else:
            ok = any(all(q in target for q in pair) for pair in actions)
        if ok:
            winning.add(mode)
    return winning


def direct(safe, working, table):
    """Forward audit on raw integer codes. No decode or backward operator."""
    winners = set()
    for policy in POLICIES:
        for start in BITS:
            pending, visited = [start], set()
            while pending:
                q = pending.pop()
                if q in visited:
                    continue
                visited.add(q)
                action = q * 2 + policy[q]
                if not (safe & (1 << q) and working & (1 << action)):
                    break
                outcomes = (table // (4 ** action)) % 4
                pending.extend(divmod(outcomes, 2))
            else:
                winners.add(start)
    return winners


def grid():
    counts = Counter()
    for safe, working, table in product(range(4), range(16), range(256)):
        game = decode(safe, working, table)
        one = step(game, game.safe)
        two = step(game, one)
        three = step(game, two)
        oracle = direct(safe, working, table)
        ahead = step(game, step(game, game.safe, foresight=True), foresight=True)
        unchecked = step(game, step(game, BITS))
        counts.update({
            "tables": 1,
            "starts": 2,
            "exit_now": len(game.safe),
            "one_round": len(one),
            "two_rounds": len(two),
            "perpetual_by_policy": len(oracle),
            "policy_mismatches": len(two ^ oracle),
            "stabilization_mismatches": len(two ^ three),
            "one_round_false_admissions": len(one - oracle),
            "foresight_false_admissions": len(ahead - oracle),
            "no_terminal_check_false_admissions": len(unchecked - oracle),
        })
    return dict(counts)


def exchange(own, partner):
    """Offer every available lesson. Only the current frontier unlocks a skill."""
    return own | {k + 1 for k in own & partner}


def ladder():
    counts = Counter()
    for a, b in product(range(8), repeat=2):
        left, right = set(range(a + 1)), set(range(b + 1))
        after = exchange(left, right), exchange(right, left)
        counts["pairs"] += 1
        counts["reciprocal"] += int(left < after[0] and right < after[1])
        counts["one_sided"] += int((left < after[0]) != (right < after[1]))
        for own, teacher, new in [(left, right, after[0]), (right, left, after[1])]:
            n, t = max(own), max(teacher)
            withheld = exchange(own, teacher - {t})
            counts["direction_checks"] += 1
            counts["full_errors"] += int(new != set(range(n + 1 + (n <= t))))
            counts["withholding_errors"] += int(withheld != set(range(n + 1 + (n < t))))
            counts["frontier_necessary"] += int(new != withheld)
            # Reuse this learner's new skill to teach the other next round.
            if n == t:
                partner_new = exchange(teacher, own)
                counts["feedback_errors"] += int(
                    exchange(partner_new, new) != partner_new | {n + 2}
                    or exchange(partner_new, own) != partner_new
                )
    return dict(counts)


if __name__ == "__main__":
    print(json.dumps({"grid": grid(), "ladder": ladder()}, indent=2, sort_keys=True))
