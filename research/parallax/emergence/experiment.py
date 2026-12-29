"""Finite reset experiments. Word i uses the bits after the leading 1 in i+1."""
from collections import Counter
from functools import cache
from itertools import product
import json
import sys

PROBES = range(31)
HISTORIES = range(7)
TEST = range(31, 255)


def suffix(i):
    return bin(i + 1)[3:]


def append(i, j):
    return int(bin(i + 1) + suffix(j), 2) - 1


def bit(table, i):
    return (table >> i) & 1


def canonical(items):
    labels = {}
    return tuple(labels.setdefault(item, len(labels)) for item in items)


def states(edges, n, swap=False):
    reached = [0]
    for i in range(1, n):
        state = reached[(i - 1) // 2]
        reached.append(edges[2 * state + ((i - 1) % 2 ^ swap)])
    return reached


def catalog():
    # Only possible responses leave this procedure. No reference machine ID.
    laws = set()
    for edges in product(range(3), repeat=6):
        reach = states(edges, len(PROBES))
        for mask in range(8):
            laws.add(sum(bit(mask, q) << i for i, q in enumerate(reach)))
    return tuple(sorted(laws))


def profile(table, i, width):
    return tuple(bit(table, append(i, j)) for j in range(width))


@cache
def partition(table):
    return canonical(profile(table, i, 7) for i in HISTORIES)


@cache
def plan(laws):
    """Compile both branches without access to any selected environment."""
    agreed = len({partition(t) for t in laws}) == 1
    if len(laws) == 1:
        return agreed, laws[0], None, None
    def score(i):
        ones = sum(bit(t, i) for t in laws)
        return max(ones, len(laws) - ones)
    i = min(PROBES, key=score)
    parts = tuple(tuple(t for t in laws if bit(t, i) == b) for b in range(2))
    assert all(parts)
    return agreed, i, plan(parts[0]), plan(parts[1])


def identify(tree, ask):
    first = None
    log = []
    while True:
        agreed, index, no, yes = tree
        if first is None and agreed:
            first = len(log)
        if no is None:
            return index, first, tuple(log)
        answer = ask(index)
        log.append((index, answer))
        tree = yes if answer else no


@cache
def quotient(table):
    # In three states the present and single-button answers already
    # separate inequivalent states. This keeps every lookup within 31 bits.
    part = partition(table)
    reps = [part.index(j) for j in range(max(part) + 1)]
    lookup = {profile(table, i, 3): part[i] for i in reps}
    assert len(lookup) == len(reps)
    edges = tuple(lookup[profile(table, append(i, a), 3)]
                  for i in reps for a in (1, 2))
    mask = sum(bit(table, i) << part[i] for i in reps)
    return edges, mask


@cache
def predict(table, swap):
    edges, mask = quotient(table)
    reach = states(edges, TEST.stop, swap)
    return tuple(bit(mask, reach[i]) for i in TEST)


def archive(laws, tree):
    # One fixed record per distinct source law. Predictions are encoded
    # losslessly as a quotient transition string plus its output mask.
    for t in laws:
        result, first, path = identify(tree, lambda i: bit(t, i))
        assert result == t
        edges, mask = quotient(result)
        trace = ''.join(f"{i:02x}" for i, _ in path)
        yield f"{t:08x} {first} {trace} {digits(edges)} {mask}"


def digits(row):
    return ''.join(map(str, row))


def join(left, right):
    return canonical(zip(left, right))


def report(rows=False):
    laws = catalog()
    tree = plan(laws)
    stop, forced, lead = Counter(), Counter(), Counter()
    for t in laws:
        recovered, first, log = identify(tree, lambda i: bit(t, i))
        assert recovered == t
        stop[len(log)] += 1
        forced[first] += 1
        lead[len(log) - first] += 1
    counts = Counter()
    for edges in product(range(3), repeat=6):
        source = states(edges, len(PROBES))
        def recover(mask):
            return identify(tree, lambda i: bit(mask, source[i]))[0]
        recovered = [recover(m) for m in range(8)]
        parts = [partition(t) for t in recovered]
        frozen = [(predict(t, True), predict(t, False)) for t in recovered]
        target = states(edges, TEST.stop, True)
        for m, task in enumerate(parts):
            new = len(set(task)) > len({bit(recovered[m], i) for i in HISTORIES})
            counts["immediate_insufficient"] += new
            correct, naive = frozen[m]
            truth = tuple(bit(m, target[i]) for i in TEST)
            twin = tuple(b ^ (i < 63) for i, b in zip(TEST, truth))
            for key, pred, goal in (("mapped", correct, truth), ("ignored", naive, truth),
                                    ("delayed", correct, twin)):
                counts[key + "_errors"] += sum(a != b for a, b in zip(pred, goal))
                counts[key + "_failed_machines"] += pred != goal
            joints = [join(task, p) for p in parts]
            for joint in joints:
                counts["protected_loss"] += joint != task
                counts["mixed"] += new and joint != task
            if rows:
                print(digits(edges), m, digits(task), *(digits(j) for j in joints))
    return dict(tables=len(laws), stop=dict(stop), forced=dict(forced),
                lead=dict(lead), **counts)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        report(True)
    elif sys.argv[1:] == ["archive"]:
        grid = catalog()
        print(*archive(grid, plan(grid)), sep="\n")
    else:
        print(json.dumps(report(), sort_keys=True, indent=2))
