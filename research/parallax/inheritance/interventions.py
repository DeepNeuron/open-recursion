"""The receiver's lookup is built once and frozen before interventions."""
from collections import Counter, defaultdict
from itertools import product
import json

if __package__:
    from .census import panel, scheme
else:
    from census import panel, scheme


def lookup(marks, wide):
    cells = defaultdict(list)
    for t, c, a in panel(wide):
        cells[marks[t], c].append((t, a))
    return cells


def run(wide, shift=False):
    marks = scheme(wide)
    cells = lookup(marks, wide)
    scores = Counter()
    sizes = Counter()
    table = list(panel(wide or shift))
    for t, c, gold in table:
        def choose(m):
            options = cells.get((m, c))
            return min(options)[1] if options else (0, 0)

        sizes[len(cells[marks[t], c])] += 1
        base = choose(marks[t])
        changes = [choose(k) for k in sorted(set(marks.values())) if k != marks[t]]
        donors = [choose(k) for k in set(marks.values()) if k != marks[t] and cells.get((k, c))]
        scores['valid_donors'] += len(donors)
        scores['separable'] += any(a != base for a in donors)
        scores['valid_route_changes'] += sum(a != base for a in donors)
        scores['exact_routes'] += base == gold
        scores['changed_routes'] += sum(a != base for a in changes)
        for values in product((0, 1), repeat=4):
            for lesson in (0, 1):
                def respond(a):
                    equal = values[a[0]] == values[2+a[1]]
                    return equal == bool(lesson)

                y = respond(gold)
                natural = respond(base)
                scores['intact'] += natural == y
                scores['blank'] += respond(choose(0)) == y
                scores['replacements'] += sum(respond(a) == y for a in changes)
                scores['flips'] += sum(respond(a) != natural for a in changes)
                scores['valid_flips'] += sum(respond(a) != natural for a in donors)
                # Negative control. An illicit archive supplies a clean copy.
                bypass = respond(choose(marks[t]))
                scores['bypass_flips'] += len(changes) * (bypass != natural)
                scores['bypass_replacements'] += len(changes) * (bypass == y)
    return dict(rows=len(table), cases=32*len(table),
                replacements_tested=32*len(table)*(len(set(marks.values()))-1),
                histories_per_cell=dict(sorted(sizes.items())), **scores)


if __name__ == "__main__":
    print(json.dumps(dict(narrow=run(False), wide=run(True),
                          narrow_on_wide=run(False, True)), indent=2, sort_keys=True))
