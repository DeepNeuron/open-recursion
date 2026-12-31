"""Reproduce the frozen menu and contrasting interventions using only Python Stdlib."""
from collections import Counter
from itertools import combinations, product
import json
from .instrument import (PORTS, SWITCHES, combine, linked, measure,
                         observe, panels, solve, triple, vote)


def independent_check(wires, book, ids, shift):
    # Construct the report sets directly from all sixteen switch combinations.
    reports = {x: set() for x in (0, 1)}
    for x, toggles in product((0, 1), product((0, 1), repeat=4)):
        row = tuple((x + sum(on for j, on in enumerate(toggles) if w & 2**j)) % 2
                    for w in wires)
        reports[x].add(row)
    assert reports[0] == set(book[:16]) and reports[1] == set(book[16:])
    assert (ids is None) != (shift is None)
    if ids is None:
        assert reports[0] == reports[1]
        assert all(book[i] == book[16 + (i ^ shift)] for i in range(16))
        return
    assert reports[0].isdisjoint(reports[1])
    # For odd subsets it suffices to check the all-zero and four unit inputs
    # to exclude every smaller width. Validate the selected subset on all rows.
    assert all(sum(r[i] for i in ids) % 2 == x for x in reports for r in reports[x])
    for n in range(1, len(ids), 2):
        for alt in combinations(PORTS, n):
            assert any(sum(book[k][i] for i in alt) % 2 for k in SWITCHES)


def suite():
    counts, windows, examples = Counter(), {}, {}
    for idx, wires in enumerate(panels()):
        effects = measure(lambda s: observe(wires, idx % 2, s))
        edges = {(i, j) for i, j in combinations(PORTS, 2)
                 if any(wires[i] & b and wires[j] & b for b in SWITCHES)}
        assert effects == wires and linked(effects) == edges
        ids, shift = solve(effects)
        three = triple(effects)
        book = [observe(wires, x, s) for x, s in product((0, 1), range(16))]
        independent_check(wires, book, ids, shift)
        counts['panels'] += 1
        counts['pairs'] += 21
        counts['triple'] += three is not None
        counts['exactWithoutTriple'] += ids is not None and three is None
        counts['ambiguousWithTriple'] += ids is None and three is not None
        key = 'width' + str(len(ids)) if ids else 'ambiguous'
        counts[key] += 1
        examples.setdefault(key, dict(index=idx, effects=wires, subset=ids, collision=shift))
        for channel, states in [('single', SWITCHES), ('all', range(16))]:
            meters = windows.setdefault(channel, {m: Counter() for m in ('vote','triple','parity')})
            for truth, state in product((0, 1), states):
                row = book[truth * 16 + state]
                answers = dict(vote=vote(row), triple=None if three is None else vote([row[i] for i in three]),
                               parity=combine(ids, row))
                for m, a in answers.items():
                    meters[m]['withheld' if a is None else 'right' if a == truth else 'wrong'] += 1
    assert not windows['all']['parity']['wrong'] and not windows['single']['triple']['wrong']
    assert counts['exactWithoutTriple'] > 0
    return dict(counts=counts, windows=windows, examples=examples)


def attacks():
    # A, B and C form a triangle. The remaining ports are overlapping copies.
    wires = (3, 5, 6, 3, 5, 6, 9)
    base = lambda s: observe(wires, 0, s)
    def edit(row, i, y):
        return tuple(y if j == i else x for j, x in enumerate(row))
    stale = (1,) + wires[1:]
    cases = []
    def case(name, sensor, live, truth, reason):
        obs = measure(sensor)
        subset, shift = solve(obs)
        answer = combine(subset, live)
        cases.append(dict(name=name, effects=obs, subset=subset, shift=shift,
                          live=live, truth=truth, answer=answer,
                          wrong=answer is not None and answer != truth, reason=reason))
    case('clean', base, base(3), 0, 'Combined switch effects cancel on the chosen triangle.')
    case('hidden global flip', base, base(3), 1, 'An unobserved common inversion mimics the clean world.')
    case('nonlinear interaction', base, edit(base(3), 0, 1), 0,
         'Switches 1 and 2 together cause an extra inversion on A. Single pulses miss it.')
    case('stale calibration', base, observe(stale, 0, 2), 0, 'A disconnects from switch 2 after calibration.')
    case('missing reading', base, edit(base(3), 1, None), 0, 'A missing response forces abstention.')
    case('one corrupt pulse', lambda s: edit(base(s), 0, 0) if s == 1 else base(s),
         base(1), 0, 'One false calibration bit can change the selected subset.')
    other = (1, 2, 4, 8, 1, 2, 4)
    case('passive agreement', lambda s: observe(other, 0, s), base(0), 0,
         'This different wiring gives the same passive observations as the triangle for both truths.')
    assert all(observe(wires, x, 0) == observe(other, x, 0) for x in (0, 1))
    # Exploratory additional fixture after the first corruption changed the
    # chosen subset but happened not to spoil its answer.
    sparse = (1, 2, 1, 1, 1, 12, 1)
    def corrupt(s):
        r = observe(sparse, 0, s)
        return edit(r, 0, 1) if s == 2 else r
    case('one corrupt pulse, false certificate', corrupt, observe(sparse, 0, 2), 0,
         'A single spurious response makes A, B, C look balanced on an ambiguous panel.')
    return cases


if __name__ == '__main__':
    print(json.dumps(suite(), indent=2))
