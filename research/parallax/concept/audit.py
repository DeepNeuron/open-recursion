"""Offline finite-panel auditor. No model calls or learned classifier."""
import json
import sys
from itertools import combinations


def _groups(keys):
    cells = {}
    for i, key in enumerate(keys):
        cells.setdefault(key, []).append(i)
    return cells.values()


def _fail(keys, menus):
    return [g for g in _groups(keys) if not set.intersection(*(menus[i] for i in g))]


def _name(x):
    if type(x) is not str or not x.strip():
        raise ValueError('use nonempty string labels')
    return x


def audit(rows):
    """Each old label includes ALL inherited evidence, including the challenge."""
    required = {'id', 'old', 'new', 'allows', 'challenge', 'action', 'reply'}
    if type(rows) is not list or not rows or len(rows) > 64:
        raise ValueError('expected 1 to 64 rows')
    for r in rows:
        if type(r) is not dict or set(r) != required:
            raise ValueError('missing or extra fields')
        for k in required - {'allows'}:
            _name(r[k])
        xs = r['allows']
        if type(xs) is not list or not xs or len(set(map(_name, xs))) != len(xs):
            raise ValueError('use a nonempty list of distinct acceptable actions')
    ids = [r['id'] for r in rows]
    if len(set(ids)) != len(rows):
        raise ValueError('duplicate case')
    old, new, norm, action, reply = ([r[k] for r in rows] for k in
                                     ['old', 'new', 'challenge', 'action', 'reply'])
    if any(len({norm[i] for i in g}) > 1 for g in _groups(old)):
        raise ValueError('old view must support the protected distinction')
    if any(len({(action[i], reply[i]) for i in g}) > 1 for g in _groups(new)):
        raise ValueError('readouts must be functions of the new view')
    menus = [set(r['allows']) for r in rows]
    joint = [{(a, n) for a in m} for m, n in zip(menus, norm)]
    pairs = list(combinations(range(len(rows)), 2))
    lost = [[ids[i], ids[j]] for i, j in pairs if new[i] == new[j] and norm[i] != norm[j]]
    fresh = [[ids[i], ids[j]] for i, j in pairs if old[i] == old[j] and new[i] != new[j]]
    # A universal task + challenge encoding exists iff each connected
    # component of the intersection graph admits one common response.
    labels = list(range(len(rows)))
    for i, j in pairs:
        if joint[i] & joint[j]:
            a, b = labels[i], labels[j]
            labels = [a if x == b else x for x in labels]
    def blocks(groups):
        return [[ids[i] for i in g] for g in groups]
    old_bad = _fail(old, menus)
    new_bad = _fail(new, menus)
    incompatible = _fail(labels, joint)
    errors = [ids[i] for i, a in enumerate(action) if a not in menus[i]]
    return dict(old_task_conflicts=blocks(old_bad), new_task_conflicts=blocks(new_bad),
                extra_splits=fresh, lost_challenge_pairs=lost,
                action_errors=errors,
                challenge_errors=[ids[i] for i, a in enumerate(reply) if a != norm[i]],
                necessary_new_information_used=bool(old_bad) and not errors,
                coarsest_joint=None if incompatible else blocks(_groups(labels)),
                incompatible_components=blocks(incompatible))


def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError('duplicate key')
    return d


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(audit(json.load(f, object_pairs_hook=unique)), indent=2))
