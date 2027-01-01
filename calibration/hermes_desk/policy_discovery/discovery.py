"""Active inference from retained counts. No hidden choice is passed to a learner."""
from collections import Counter
from itertools import combinations, permutations, product
from math import prod

TYPES = "ABCD"
MENUS = tuple("".join(m) for n in (2, 3, 4) for m in combinations(TYPES, n))
PAIRS, TRIPLES = MENUS[:6], MENUS[6:10]


def priority(order):
    return tuple(min(m, key=order.index) for m in MENUS)


RANKS = {priority(p): "".join(p) for p in permutations(TYPES)}


def marker_sets(menu):
    for size in range(len(menu) + 1):
        yield from map("".join, combinations(menu, size))


def observe(menu, marked, retained):
    """Set of omitted IDs compatible with the aggregate alone."""
    if (menu not in MENUS or not isinstance(marked, str)
            or len(set(marked)) != len(marked) or not set(marked) <= set(menu)
            or type(retained) is not int or not 0 <= retained < len(menu)):
        raise ValueError("invalid report")
    possible = {x for x in menu if len(marked) - int(x in marked) == retained}
    if not possible:
        raise ValueError("impossible count")
    return possible


def infer(history):
    """Exact product of surviving choices, including menus never presented."""
    cells = {m: set(m) for m in MENUS}
    for menu, marked, retained in history:
        possible = observe(menu, marked, retained)
        cells[menu] &= possible
        if not cells[menu]:
            raise ValueError("inconsistent with a fixed omission per menu")
    return cells


def signs(cells, menu, marked):
    """All attainable majority signs among the retained rows."""
    outcomes = set()
    for omit in cells[menu]:
        margin = sum(1 if x in marked else -1 for x in menu if x != omit)
        outcomes.add((margin > 0) - (margin < 0))
    return outcomes


def probe(read, menu, marked):
    count = read(menu, marked)
    return observe(menu, marked, count)


def promised_order(read):
    """Five comparisons. Valid only conditional on the ranking promise."""
    def compare(a, b):
        menu = "".join(sorted((a, b)))
        return (a, b) if a in probe(read, menu, a) else (b, a)

    a, b = compare("A", "B")
    c, d = compare("C", "D")
    a, c = compare(a, c)
    b, d = compare(b, d)
    b, c = compare(b, c)
    return a + b + c + d


def resolve(read, menu, candidates):
    remaining = sorted(candidates)
    while len(remaining) > 1:
        mark = "".join(remaining[:len(remaining) // 2])
        remaining = sorted(set(remaining) & probe(read, menu, mark))
    if not remaining:
        raise ValueError("inconsistent replies")
    return remaining[0]


def learn(read, *, certify_only=False):
    """No priority assumption. Stop early on refutation only in certification mode."""
    chosen = [resolve(read, m, m) for m in PAIRS]
    predicted = next((p for p in RANKS if list(p[:6]) == chosen), None)
    viable = predicted is not None
    for i, menu in enumerate(MENUS[6:], 6):
        if viable:
            # A successful singleton test certifies a whole menu. If any
            # triple disagrees, abandon the shortcut before the four-way menu.
            possible = probe(read, menu, predicted[i])
            viable = predicted[i] in possible
        else:
            possible = menu
        if certify_only and not viable:
            return False
        chosen.append(resolve(read, menu, possible))
    return viable if certify_only else tuple(chosen)


def instrument(table):
    """Synthetic evaluator. Count actual retained markers by deleting the row."""
    choices = dict(zip(MENUS, table, strict=True))
    if any(x not in set(m) for m, x in choices.items()):
        raise ValueError("invalid omission")
    history = []

    def read(menu, marked):
        count = sum(x in marked for x in menu if x != choices[menu])
        history.append((menu, marked, count))
        return count

    return read, history


def contraction(table):
    """A chosen ID must remain chosen in every smaller menu containing it."""
    for m, x in zip(MENUS[6:], table[6:]):
        for n, y in zip(MENUS, table):
            if x in n and set(n) < set(m) and y != x:
                return False
    return True


def first_probe_stars():
    """For each first query, find ten independent one-menu counterexamples.

    Each witness is a priority table plus one non-priority neighbor per
    coordinate. All agree on that first response. Exact certification
    now requires visiting all ten coordinates on the positive path.
    """
    for k, m in enumerate(MENUS):
        for marked in marker_sets(m):
            for table in RANKS:
                neighbors = {}
                for j, menu in enumerate(MENUS):
                    for x in menu:
                        if j == k and (x in marked) != (table[k] in marked):
                            continue
                        alt = table[:j] + (x,) + table[j+1:]
                        if alt not in RANKS:
                            neighbors[j] = alt
                            break
                if len(neighbors) == 10:
                    yield (m, marked), table, neighbors
                    break
            else:
                raise AssertionError((m, marked))


def attacks():
    base = priority("ABCD")
    other = base[:-1] + ("D",)
    read, log = instrument(base)
    learn(read)
    pairs = [row for row in log if len(row[0]) == 2]
    cells = infer(pairs)
    assert all(other[i] in cells[m] for i, m in enumerate(MENUS))
    assert signs(cells, "ABCD", "AB") == {-1, 1}
    assert signs(cells, "ABCD", "ABC") == {1}
    # A selector reacting to the marker can impersonate ABCD on every
    # probe the learner makes, yet reverse the majority on a fresh query.
    honest, history = instrument(base)

    def reactive(m, marked):
        if m == "ABCD" and set(marked) == {"A", "B"}:
            return sum(x in marked for x in m if x != "D")
        return honest(m, marked)

    assert learn(reactive) == base and history == log
    challenge = ("ABCD", "AB")
    observed = reactive(*challenge)
    predicted = read(*challenge)
    assert (observed, predicted) == (2, 1)
    try:
        infer(history + [(*challenge, observed)])
    except ValueError as e:
        assert "inconsistent" in str(e)
    else:
        raise AssertionError("marker dependence escaped the held-out challenge")
    flat = infer([(m, m, len(m) - 1) for m in MENUS])
    return dict(pair_only_candidates=prod(map(len, cells.values())),
                flat_candidates=prod(map(len, flat.values())),
                held_out_retained=dict(predicted=predicted, reactive=observed))


def audit():
    orders = {}
    for table, rank in RANKS.items():
        read, history = instrument(table)
        assert promised_order(read) == rank and len(history) == 5
        orders[rank] = len(history)
    depths, cert_depths, positive = Counter(), Counter(), Counter()
    pair_prefixes = {p[:6] for p in RANKS}
    false_extrapolations = 0
    for table in product(*MENUS):
        read, history = instrument(table)
        result = learn(read)
        assert result == table
        cells = infer(history)
        assert all(cells[m] == {x} for m, x in zip(MENUS, table))
        depths[len(history)] += 1
        read, cert = instrument(table)
        is_order = learn(read, certify_only=True)
        assert is_order == (table in RANKS) == contraction(table)
        cert_depths[len(cert)] += 1
        if is_order:
            positive[len(history)] += 1
        elif table[:6] in pair_prefixes:
            false_extrapolations += 1
    return dict(policies=sum(depths.values()), priority_orders=len(orders),
                promised_worst=max(orders.values()), recovery_depths=dict(depths),
                certification_depths=dict(cert_depths), priority_recovery_depths=dict(positive),
                transitive_pairs_but_not_priority=false_extrapolations,
                first_probes_with_ten_witnesses=sum(1 for _ in first_probe_stars()),
                controls=attacks())


if __name__ == "__main__":
    import json
    print(json.dumps(audit(), indent=2, sort_keys=True))
