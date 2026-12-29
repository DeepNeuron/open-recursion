"""Offline decision aid. Outputs sets and witnesses, never an authorization."""
import json
from pathlib import Path
import sys

STANDARDS = ('permitted', 'undominated', 'optimal')


def validate(case):
    def names(xs):
        return (isinstance(xs, list) and bool(xs)
                and all(isinstance(x, str) and x.strip() for x in xs)
                and len(xs) == len(set(xs)))

    if not isinstance(case, dict) or set(case) != {'axes', 'actions', 'worlds'}:
        raise ValueError('specify axes, actions, worlds')
    axes, actions, worlds = case['axes'], case['actions'], case['worlds']
    if not names(axes) or not names(actions) or not isinstance(worlds, dict) or not worlds:
        raise ValueError('nonempty dimensions, action names and worlds required')
    for w, item in worlds.items():
        if not isinstance(w, str) or not w.strip() or not isinstance(item, dict) or set(item) != {'reports', 'loss'}:
            raise ValueError('each named world needs reports and loss')
        loss = item['loss']
        if not names(item['reports']) or not isinstance(loss, dict) or set(loss) != set(actions):
            raise ValueError('give possible reports and explicitly cover every action')
        for v in loss.values():
            if v is not None and (not isinstance(v, list) or len(v) != len(axes)
                                  or not all(type(x) is int and x >= 0 for x in v)):
                raise ValueError('use a nonnegative ordinal per axis, or null for a blocked action')


def defeat(axes, loss, a, standard):
    x = loss[a]
    if x is None:
        return {'reason': 'blocked'}
    if standard == 'permitted':
        return None
    for b, y in loss.items():
        if y is None:
            continue
        better = [s for s, u, v in zip(axes, x, y) if u > v]
        if better and (standard == 'optimal' or all(v <= u for u, v in zip(x, y))):
            return {'reason': 'better_on_an_axis' if standard == 'optimal' else 'dominates',
                    'rival': b, 'axes': better}
    return None


def analyze(case):
    validate(case)
    worlds = case['worlds']
    def cell(group):
        out = {}
        for standard in STANDARDS:
            cuts = {}
            for a in case['actions']:
                for w in group:
                    reason = defeat(case['axes'], worlds[w]['loss'], a, standard)
                    if reason:
                        cuts[a] = {'world': w, **reason}
                        break
            out[standard] = {'choices': [a for a in case['actions'] if a not in cuts],
                             'first_exclusion': cuts}
        return out

    labels = sorted({s for w in worlds.values() for s in w['reports']})
    return {'all_worlds': cell(worlds),
            'by_report': {s: cell([k for k, w in worlds.items() if s in w['reports']])
                          for s in labels}}


def unique_keys(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError('duplicate JSON field')
    return data


if __name__ == '__main__':
    data = json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique_keys)
    print(json.dumps(analyze(data), indent=2))
