"""Exploratory tests. Tables model declared contracts. No external services."""
from collections import Counter
from itertools import product
import json

from cases import audit, extra_policy, frontier, tight, conflict


def channels():
    # Both functions see the same context c. Each table is two Boolean slices.
    count = Counter()
    for reader, target in product(product((0, 1), repeat=4), repeat=2):
        delta = []
        for c in (0, 1):
            low, high = reader[2*c:2*c+2]
            u, v = target[2*c:2*c+2]
            d = target[2*c+high] - target[2*c+low]
            assert d == (high-low)*(v-u)
            delta.append(d)
        a, b = delta
        assert (a+b)**2 + (a-b)**2 == 2*(a*a+b*b)
        acts = reader[0] != reader[1] or reader[2] != reader[3]
        sensitive = target[0] != target[1] or target[2] != target[3]
        if not acts:
            count['unread'] += 1
        elif not sensitive:
            count['target_constant_in_action'] += 1
        elif not any(delta):
            count['misaligned'] += 1
        elif sum(delta) == 0:
            count['pivotal_but_cancelled'] += 1
        else:
            count['signed_effect'] += 1
    return count


def labels(rows):
    """Minimum menu size for zero loss, None if the menu cannot cover."""
    from itertools import combinations
    for k in range(1, len(rows[0])+1):
        for choices in combinations(range(len(rows[0])), k):
            if all(min(r[j] for j in choices) == 0 for r in rows):
                return k
    return None


def contracts():
    # Columns skip, repeat. Histories no durable effect / already delivered.
    retry = [(1, 0), (0, 2)]
    # One shared receipt record when observation has collapsed the two rows.
    collapsed = [tuple(max(col) for col in zip(*retry, strict=True))]
    # A defined idempotent operation is assumed available here, not upstream.
    dedup = [r + (0,) for r in retry]
    # Pass or flag a trajectory after paths rejoin. A post-run flag changes
    # the classification, not the original path. No drift / drift then return.
    replay = [(0, 1), (1, 0)]
    # Hypothetical campaign model. One guard per contact, independently
    # pending or effective. One action policy selects a subset to execute.
    statuses = list(product((0, 1), repeat=3))
    batch = [[int(any(before == send for before, send in zip(state, mask, strict=True)))
              for mask in statuses] for state in statuses]
    # If the only supported loss is a duplicate, skipping all is adequate.
    result = dict(replay_endpoint=labels([(0, 1), (0, 1)]),
                  replay_path=labels(replay), retry=labels(retry),
                  retry_collapsed=labels(collapsed), retry_idempotent=labels(dedup),
                  retry_duplicate_only=labels([(0, 0), (0, 2)]),
                  batch=labels(batch))
    assert list(result.values()) == [1, 2, 2, None, 1, 1, 8]
    return result


def delayed():
    # Two public controls, with an immediate response to either. Both lead
    # to the same next decision. The public state excludes the hidden hazard.
    # Actions here and at the terminal decision are open-loop choices.
    def trace(h, a, guard):
        return ((a, 'ready'), (h and not guard, 'done'))
    for a in (0, 1):
        for guard in (0, 1):
            assert trace(0, a, guard)[0] == trace(1, a, guard)[0]
            assert (trace(0, a, guard) != trace(1, a, guard)) == (not guard)


def run():
    delayed()
    for k in range(1, 11):
        assert conflict(tight(k), k)
        if k > 1:
            assert conflict(extra_policy(k), k)
    return dict(channels=channels(), contracts=contracts(),
                xor=audit('xor'), interlock=audit('xor', interlock=True),
                hazard=[frontier(k) for k in range(1, 5)],
                cheap_guard=frontier(2, nuisance=2))


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
