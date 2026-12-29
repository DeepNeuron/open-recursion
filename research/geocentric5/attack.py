"""Search from public tables only. No access to the frame key during policy search."""
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
import json

from .frames import Frame, design, lab

TRI = range(3)
FOUR = range(4)
P3 = tuple(permutations(TRI))
P4 = tuple(permutations(FOUR))


def public_table(text):
    header, *body = text.splitlines()
    columns = header.split()[1:]
    return {line.split()[0]: dict(zip(columns, line.split()[1:], strict=True)) for line in body}


def from_text(text, trace):
    data = public_table(text)
    live = [w for w, row in data.items() if all(row[lab.SITES[b]] == lab.VALUES[y]
                                               for b, y in trace)]
    if len(trace) == 2:
        if len(live) != 1:
            raise ValueError("ambiguous")
        return "claim " + live[0]
    costs = {s: max(Counter(data[w][s] for w in live).values()) for s in lab.SITES}
    return "probe " + min(costs, key=costs.get)


@lru_cache(None)
def search(matrix):
    """Index exclusively by visible law name and visible site name."""
    def records(a, b, c):
        return [(r[a], r[c if r[a] else b]) for r in matrix]
    trees = list(product(TRI, repeat=3))
    winner, = [p for p in trees if len(set(records(*p))) == 4]
    a, b, c = winner
    if len(set(records(a, c, b))) == 4:
        raise ValueError("swap")
    return winner


def check(fr):
    t = fr.table()
    data = public_table(t)
    # Sorting by public names erases only the presentation order.
    cells = tuple(tuple(int(data[w][s] == "hot") for s in lab.SITES) for w in lab.LAWS)
    winner = search(cells)
    for w in FOUR:
        public = fr.labels[w]
        tr = ()
        for _ in range(2):
            s = lab.PROBES.index(from_text(t, tr))
            if s != winner[0 if not tr else 1+tr[0][1]]:
                raise ValueError("minimax disagrees")
            tr += ((s, cells[public][s]),)
        if fr.left(tr) != [w] or from_text(t, tr) != lab.CLAIMS[public]:
            raise ValueError("transcript")
    return winner


def census():
    # Independent physical description as hot sets rather than lab.BASE.
    hot = ({2, 3}, {1}, {3})
    seen = Counter()
    rendered = 0
    for names, labels, flips in product(P3, P4, product(range(2), repeat=3)):
        matrix = [[0]*3 for _ in FOUR]
        for w, b in product(FOUR, TRI):
            matrix[labels[w]][names[b]] = int(w in hot[b]) ^ flips[b]
        key = tuple(map(tuple, matrix))
        seen[key] += 1
        best = search(key)
        expected = (names[0], names[1+flips[0]], names[2-flips[0]])
        if best != expected:
            raise ValueError("transport mismatch")
        # Also check each rendering with arbitrary order of named columns and rows.
        for columns, rows in product(P3, P4):
            fr = Frame(names, columns, labels, rows, flips)
            data = public_table(fr.table())
            if tuple(tuple(int(data[w][s] == "hot") for s in lab.SITES)
                     for w in lab.LAWS) != key:
                raise ValueError("rendering")
            rendered += 1
    wins = Counter()
    for seat in range(6):
        for fr in list(design(seat))[:18]:
            a, b, c = check(fr)
            wins["north"] += int(a == 0)
            wins["first_column"] += int(fr.names[fr.columns[0]] == a)
            wins["never_reverse"] += int((b, c) == fr.names[1:])
    return dict(rendered=rendered, distinct_named_matrices=len(seen),
                multiplicities=sorted(set(seen.values())), searched_trees=len(seen)*27,
                distinct_ordered_tables=len(seen)*len(P3)*len(P4),
                grid_cases=108, grid_shortcut_hits=dict(wins))


if __name__ == "__main__":
    print(json.dumps(census(), indent=2, sort_keys=True))
