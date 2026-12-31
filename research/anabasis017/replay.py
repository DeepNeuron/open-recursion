"""Enumerate hidden rooms and invert observed experiments independently."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from .reader import ORDER, discover


def move(table, mode, donor, recipient):
    """Hidden simulator. Carry bits follow the donor. Others refresh locally."""
    return (table[donor] & mode) | (table[recipient] & (3 - mode))


def reference(table):
    """Try every Boolean decoder on each nonempty projection."""
    x = [v // 2 for v in table]
    y = [v % 2 for v in table]
    keys = []
    for group, values in ((1, y), (2, x), (3, table)):
        width = 4 if group == 3 else 2
        if any(all(rule[v] == int(i >= 4) for i, v in enumerate(values))
               for rule in product((0, 1), repeat=width)):
            keys.append(group)
    if len(keys) > 1:
        keys.remove(3)
    return tuple(keys)


def carriers(groups, mode):
    return tuple(g for g in groups if mode in (3, g))


def compatible(table, probes):
    """Partition all carry modes by transplant outcomes using column tuples."""
    xy = [divmod(v, 2) for v in table]
    return [tuple(tuple(xy[d if follows else r][j]
                        for j, follows in enumerate(divmod(m, 2)))
                  for d, r in probes) for m in range(4)]


def alternatives(groups, signatures, mode):
    return {carriers(groups, j) for j in range(4) if signatures[j] == signatures[mode]}


def audit():
    source = Path(__file__).with_name('reader.py').read_bytes()
    if sha256(source).hexdigest() != 'da272019208bfb049c2034629ee3c2cb83c05e2f9f5b04baf01fd992163f1bcf':
        raise ValueError('reader changed after freeze')
    counts, costs, kinds = Counter(), Counter(), Counter()
    for table in product(range(4), repeat=8):
        groups = reference(table)
        kinds[str(groups)] += 1
        responsive = sum(bit for bit in (1, 2) if any(
            (table[i] & bit) != (table[i + 4] & bit) for i in range(4)))
        passive = table[0] != table[7]
        counts.update(tables=1, readable=bool(groups), matched_positive=passive,
                      matched_false_positive=passive and not groups,
                      joint_only=groups == (3,),
                      responsive_but_unreadable=bool(responsive) and not groups,
                      lost_by_response_filter=bool(groups) and not carriers(groups, responsive))
        if groups:
            assert passive
            restricted = compatible(table, [(i, i + 4) for i in range(4)])
        for mode in range(4):
            log, moves = [], []

            def read(i):
                log.append(i)
                return table[i]

            def swap(d, r):
                moves.append((d, r))
                return move(table, mode, d, r)

            result = discover(read, swap)
            assert tuple(log) == result.trials == ORDER[:len(log)]
            assert tuple(result.decoders) == groups
            assert result.carried == carriers(groups, mode)
            counts.update(worlds=1, carry_readable=bool(result.carried))
            if mode == 0:
                costs[len(log)] += 1
            if not groups:
                i, j = result.collision
                assert i in log and j in log and table[i] == table[j] and i // 4 != j // 4
                assert not moves and result.move is None
                continue
            assert result.collision is None and len(log) == 8 and moves == [result.move]
            for group, rule in result.decoders.items():
                for i, v in enumerate(table):
                    assert rule[v & group] == i // 4
                    counts['decoded'] += 1
            sig = compatible(table, moves)
            assert alternatives(groups, sig, mode) == {result.carried}
            counts.update(transplants=1,
                          unresolved_without_move=len(alternatives(groups, [()] * 4, mode)) > 1,
                          unresolved_matched_moves=len(alternatives(groups, restricted, mode)) > 1,
                          unresolved_mode=sig.count(sig[mode]) > 1)
    return dict(counts=counts, readout_families=kinds, trials_per_table=costs,
                early_rejections=sum(v for k, v in costs.items() if k < 8),
                calibration_trials=sum(k * v for k, v in costs.items()))


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True, indent=2))
