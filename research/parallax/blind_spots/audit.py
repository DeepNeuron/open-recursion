"""Audit a small synthetic panel. No case IDs are supplied to a policy."""
import itertools as it
import json
import sys


def names(xs, limit, empty=False):
    if (type(xs) is not list or len(xs) > limit or (not xs and not empty)
            or any(type(x) is not str or not x.strip() for x in xs)
            or len(set(xs)) != len(xs)):
        raise ValueError("expected distinct nonblank names within panel limits")
    return xs


def subsets(items):
    for k in range(1, len(items) + 1):
        yield from it.combinations(items, k)


def audit(data):
    if type(data) is not dict or set(data) != {'actions', 'cases', 'questions'}:
        raise ValueError("expected actions, cases and questions")
    actions = names(data['actions'], 10)
    questions = names(data['questions'], 12, empty=True)
    rows = data['cases']
    if type(rows) is not list or not 1 <= len(rows) <= 12:
        raise ValueError("expected 1 to 12 cases")
    groups = {}
    for row in rows:
        if type(row) is not dict or set(row) != {'id', 'view', 'allows', 'answers'}:
            raise ValueError("invalid case fields")
        names([row['view']], 1)
        allowed = names(row['allows'], len(actions))
        if not set(allowed) <= set(actions):
            raise ValueError("unknown action")
        values = row['answers']
        if type(values) is not list or len(values) != len(questions):
            raise ValueError("require one answer per question")
        for v in values:
            names([v], 1)
        groups.setdefault(row['view'], []).append(row)
    names([r['id'] for r in rows], 12)
    conflicts = []
    details = {}
    for view, group in groups.items():
        found = []
        for subset in subsets(group):
            ids = [r['id'] for r in subset]
            if any(s.issubset(ids) for s in found):
                continue
            if set.intersection(*(set(r['allows']) for r in subset)):
                continue
            found.append(set(ids))
            splits = [q for i, q in enumerate(questions)
                      if len({r['answers'][i] for r in subset}) > 1]
            conflicts.append(dict(view=view, cases=ids, splitters=splits))
        options = [(sum(set(menu).isdisjoint(r['allows']) for r in group), menu)
                   for menu in subsets(actions)]
        details[view] = [min((e, m) for e, m in options if len(m) <= k)
                         for k in range(1, len(actions) + 1)]
    frontier = [sum(curve[i][0] for curve in details.values()) for i in range(len(actions))]
    chosen = next((qs for qs in it.chain([()], subsets(questions))
                   if all(set(qs).intersection(c['splitters']) for c in conflicts)), None)
    return dict(minimal_conflicts=conflicts, minimum_questions=chosen,
                minimum_errors_by_k=frontier, minimum_exact_labels=frontier.index(0) + 1,
                errors_and_menus_by_view=details)


def unique(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("duplicate key")
    return out


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(audit(json.load(f, object_pairs_hook=unique)), indent=2))
