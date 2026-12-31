"""Post-hoc sensitivity to tie breaking, outside the registered comparison."""
from functools import lru_cache
from .discovery import Planner, panels


def best_greedy(q):
    @lru_cache(None)
    def depth(live):
        if not q.pairs(live):
            return 0
        options = [(q.pairs(n)+q.pairs(y), n, y) for p, n, y in q.splits(live)]
        best = min(options)[0]
        return 1 + min(max(depth(n), depth(y)) for s, n, y in options if s == best)
    return depth(255)


def losses():
    return [i for i, w in enumerate(panels()) if
            best_greedy(Planner(w)) > Planner(w).plan(255)[0]]


if __name__ == '__main__':
    print(losses())
