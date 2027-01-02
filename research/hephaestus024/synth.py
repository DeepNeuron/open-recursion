"""Exact search over unordered banks of signed optical taps."""
from itertools import combinations, product
import json


def taps(row):
    return sum(map(abs, row))


def canonical(row):
    return next((x for x in row if x), 0) == 1


MENU = sorted(filter(canonical, product((0, 1, -1), repeat=4)),
              key=lambda r: (taps(r), r))
WORLDS = [(1, *x) for x in product((-1, 1), repeat=3)]
PAIRS = list(combinations(range(8), 2))
ALL = (1 << len(PAIRS)) - 1
COST = list(map(taps, MENU))


def comparisons(gap):
    """Bit k says which pair of worlds is separated by two ports."""
    bank = [[abs(sum(x*y for x, y in zip(w, r))) for w in WORLDS] for r in MENU]
    edges = [[0]*len(MENU) for _ in MENU]
    for a, b in combinations(range(len(MENU)), 2):
        delta = [x-y for x, y in zip(bank[a], bank[b])]
        mask = sum(1 << k for k, (i, j) in enumerate(PAIRS)
                   if min(delta[i], delta[j]) <= -gap and max(delta[i], delta[j]) >= gap)
        edges[a][b] = edges[b][a] = mask
    return edges


def covers(edges, ports):
    mask = 0
    for i, j in combinations(ports, 2):
        mask |= edges[i][j]
    return mask == ALL


def minimum(gap, loss):
    edges = comparisons(gap)
    # A permutation and sign changes of the four inputs permute the worlds
    # modulo global sign. Every cheapest-tap row can thus be moved to the
    # first row of that weight. No other constraint is imposed on the rest.
    roots = [COST.index(d) for d in (1, 2, 3, 4)]
    for size in range(4 + loss, 9):  # Three surviving ports have only 6 orders.
        best = None
        for root in roots:
            if best and COST[root]*size >= best[0]:
                break
            # In the loss case first demand that deleting the root works.
            for rest in combinations(range(root+1, len(MENU)), size-1):
                panel = (root,) + rest
                if not covers(edges, rest if loss else panel):
                    continue
                cost = sum(COST[i] for i in panel)
                if best and cost >= best[0]:
                    continue
                if loss and not all(covers(edges, panel[:j]+panel[j+1:])
                                    for j in range(1, size)):
                    continue
                best = cost, panel
                if cost == size*COST[root]:
                    break
        if best:
            return dict(gap=gap, loss=loss, ports=size, taps=best[0],
                        rows=[MENU[i] for i in best[1]])
    raise ValueError("no bank found through eight ports")


def freeze():
    return {name: minimum(gap, loss) for name, gap, loss in
            (("ideal", 1, 0), ("robust", 2, 0), ("protected", 2, 1))}


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2, sort_keys=True))
