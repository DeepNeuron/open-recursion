from collections import Counter
from itertools import combinations
from .discovery import MENU, CAP, Planner, feasible, flash, panels, probes
import json


def check_fixed(panel, fixed):
    """Brute-force all shorter schedules after merging identical columns."""
    cuts = {tuple(flash(w, p) for w in panel) for p in probes()}
    def separates(rows):
        return all(any(col[i] != col[j] for col in rows)
                   for i in range(4) for j in range(4, 8))
    assert separates([tuple(flash(w, p) for w in panel) for p in fixed])
    assert not any(separates(cols) for cols in combinations(cuts, len(fixed)-1))


def suite():
    counts, hist, examples = Counter(), {k: Counter() for k in ('optimal','fixed','greedy')}, {}
    for index, panel in enumerate(panels()):
        q = Planner(panel)
        d, p = q.plan(255)
        g = q.plan(255, True)[0]
        fixed = q.fixed()
        assert fixed and d <= len(fixed) and d <= g
        assert feasible(panel, CAP, d) and not feasible(panel, CAP, d-1)
        check_fixed(panel, fixed)
        small = Planner(panel, MENU["ordinary_max_width"])
        assert all(h == 0 for h in small.rows.values())
        assert small.plan(255)[1] is None and small.fixed() is None
        for k, n in zip(hist, [d, len(fixed), g]):
            hist[k][str(n)] += 1
        for k, flag in [('adaptiveSaving', d < len(fixed)), ('greedyLoss', d < g)]:
            counts[k] += flag
            if flag and k not in examples:
                examples[k] = dict(index=index, panel=panel, depth=d, first=p,
                                   greedy=g, fixed=fixed)
        counts['panels'] += 1
        misses = 0
        for w in panel:
            sensor = lambda x: flash(w, x)
            for name, b, greedy in [('optimal', d, False), ('short', d-1, False),
                                    ('greedy', g, True), ('greedyAtOptimum', d, True)]:
                ans, trace = q.run(sensor, b, greedy)
                counts[name + 'Cost'] += len(trace)
                outcome = 'Withheld' if ans is None else 'Right' if ans == w % 2 else 'Wrong'
                counts[name + outcome] += 1
                if name == 'short':
                    misses += ans is None
                else:
                    assert ans is not None or name == 'greedyAtOptimum'
                assert ans is None or ans == w % 2
        assert misses
    return dict(counts=counts, depths=hist, examples=examples)


def attacks():
    out = []
    def save(name, i, trigger, actual, sensor, cap=CAP, limit=None, greedy=False):
        worlds = list(panels())[i]
        planner = Planner(worlds, cap)
        d = Planner(worlds).plan(255)[0]
        answer, trace = planner.run(sensor, d if limit is None else limit, greedy)
        out.append(dict(name=name, index=i, worlds=worlds, trigger=trigger,
                        actual=actual, answer=answer, trace=trace,
                        wrong=answer is not None and answer != actual))
    for i, worlds in enumerate(panels()):
        q = Planner(worlds)
        d = q.plan(255)[0]
        w = worlds[0]
        good = lambda x: flash(w, x)
        if i == 0:
            save('clean', i, w, 1, good)
            save('power cap two', i, w, 1, good, cap=2)
            save('indistinguishable bypass', i, w, 0, good)
            save('missing response', i, w, 1, lambda x: None)
        for v in worlds:
            sense = lambda x: flash(v, x)
            if i == 0 and q.run(sense, d-1)[0] is None:
                if not any(c['name'] == 'budget one below optimum' for c in out):
                    save('budget one below optimum', i, v, v%2, sense, limit=d-1)
            if not any(c['name'] == 'one flipped response' for c in out):
                for p, _ in q.run(sense, d)[1]:
                    broken = lambda x: sense(x) ^ int(x == p)
                    if q.run(broken, d)[0] == 1-v%2:
                        save('one flipped response', i, v, v%2, broken)
                        break
            if not any(c['name'] == 'greedy split' for c in out) and q.run(sense, d, True)[0] is None:
                save('greedy split', i, v, v%2, sense, greedy=True)
        if not any(c['name'] == 'unmodeled trigger' for c in out):
            for u in range(1, 64):
                if u not in worlds and u.bit_count() in (3, 4):
                    ext = lambda x: flash(u, x)
                    if q.run(ext, d)[0] == 1-u%2:
                        save('unmodeled trigger', i, u, u%2, ext)
                        break
        if len(out) == 8:
            break
    return out


if __name__ == '__main__':
    print(json.dumps(suite(), indent=2))
