"""Recover ordered tie groups under a fixed, deterministic stable sort model."""

from collections.abc import Callable

Order = tuple[str, ...]
Blocks = tuple[frozenset[str], ...]


def discover(items: Order, observe: Callable[[Order], Order]) -> Blocks:
    """Use two independent resets on the same distinct items, in opposite orders.

    A successful result describes the unique ordered partition consistent with
    these responses in this model. Other implementations can mimic both calls.
    """
    if not items or len(set(items)) != len(items):
        raise ValueError("need a nonempty batch of distinct item IDs")
    reverse = items[::-1]
    left = tuple(observe(items))
    right = tuple(observe(reverse))
    for response in (left, right):
        if len(response) != len(items) or set(response) != set(items):
            raise ValueError("response must be a permutation of the batch")

    # Stable ties reverse within each block. A boundary remains ordered.
    position = {item: i for i, item in enumerate(right)}
    rank = {left[0]: 0}
    blocks = [{left[0]}]
    for x, y in zip(left, left[1:]):
        if position[x] < position[y]:
            blocks.append(set())
        blocks[-1].add(y)
        rank[y] = len(blocks) - 1

    # Pairwise decisions alone can contradict one another. Replay both full
    # permutations, including the input order *inside* inferred ties.
    if any(tuple(sorted(batch, key=rank.__getitem__)) != result
           for batch, result in ((items, left), (reverse, right))):
        raise ValueError("no fixed stable ordering explains both observations")
    return tuple(frozenset(block) for block in blocks)


if __name__ == "__main__":
    seed = ("Alpha", "Beta", "Gamma")
    for keys in ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 2)):
        ranks = dict(zip(seed, keys, strict=True))

        def observe(batch):
            return tuple(sorted(batch, key=ranks.__getitem__))

        blocks = discover(seed, observe)
        print(" ".join(observe(seed[::-1])), "=>", " < ".join(
            " = ".join(sorted(block)) for block in blocks))
