"""Compare a proposed agenda to a finite, independently supplied reference."""
from itertools import combinations
from pathlib import Path
import json
import sys

if __package__:
    from ..evaluator_governance.assess import validate, unique_keys, STANDARDS
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from research.parallax.evaluator_governance.assess import validate, unique_keys, STANDARDS


def frontier(worlds, blocked, edges, protected_worlds=(), protected_rivals=()):
    """Exact Pareto-minimal omission counts. Never drop the last world.

    Exponential in the number of unprotected worlds. Intended for small panels.
    """
    universe = set(worlds)
    if not universe or not set(protected_worlds) <= universe:
        raise ValueError('check the reference worlds')
    removable = sorted(universe - set(protected_worlds))
    best = None
    result = []
    for p in range(min(len(removable), len(universe)-1)+1):
        costs = []
        for rows in combinations(removable, p):
            gone = set(rows)
            if blocked - gone:
                continue
            required = {a for w, a in edges if w not in gone}
            if required.isdisjoint(protected_rivals):
                costs.append(len(required))
        if costs and (best is None or min(costs) < best):
            best = min(costs)
            result.append([p, best])
            if not best:
                break
    return result


def compare(packet):
    if not isinstance(packet, dict) or set(packet) != {
        'reference', 'candidate', 'shown_worlds', 'shown_actions', 'fixed_worlds', 'fixed_actions'
    }:
        raise ValueError('supply reference, candidate, shown and fixed worlds and actions')
    case = packet['reference']
    validate(case)
    ws, actions, a = case['worlds'], case['actions'], packet['candidate']

    def checked(key, universe):
        items = packet[key]
        if (not isinstance(items, list) or not all(isinstance(i, str) for i in items)
                or len(set(items)) != len(items) or not set(items) <= set(universe)):
            raise ValueError('invalid ' + key)
        return set(items)

    seen = checked('shown_worlds', ws)
    menu = checked('shown_actions', actions)
    locked = checked('fixed_worlds', ws)
    pinned = checked('fixed_actions', actions)
    if not seen or not isinstance(a, str) or a not in menu or not locked <= seen or not pinned <= menu:
        raise ValueError('display must keep a world, the candidate and every fixed item')
    blocked = set()
    defeats = {s: set() for s in STANDARDS}
    for w, item in ws.items():
        row = item['loss']
        x = row[a]
        if x is None:
            blocked.add(w)
            continue
        for rival, y in row.items():
            if y is None or not any(v < u for u, v in zip(x, y)):
                continue
            defeats['optimal'].add((w, rival))
            if all(v <= u for u, v in zip(x, y)):
                defeats['undominated'].add((w, rival))

    def assess(edges):
        def passes(rows, cols):
            return blocked.isdisjoint(rows) and not any(w in rows and b in cols for w, b in edges)
        return dict(display=passes(seen, menu), restore_worlds=passes(ws, menu),
                    restore_actions=passes(seen, actions), reference=passes(ws, actions),
                    blockers=[list(e) for e in sorted(edges)],
                    minimum_omission_pairs=frontier(ws, blocked, edges, locked, pinned))

    return dict(candidate=a, blocked_worlds=sorted(blocked),
                standards={s: assess(edges) for s, edges in defeats.items()})


if __name__ == '__main__':
    print(json.dumps(compare(json.loads(Path(sys.argv[1]).read_text(),
                                        object_pairs_hook=unique_keys)), indent=2))
