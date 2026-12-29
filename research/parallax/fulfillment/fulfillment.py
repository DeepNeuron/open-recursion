"""PRE-8276. Exact finite worlds and a bounded-disagreement sensitivity check."""
from argparse import ArgumentParser
from typing import NamedTuple

WORLDS = {"creation": 8, "mixed": 5, "report only": 2, "harm": 0}


def observe(world, rank, act, clean=False):
    """Same rank in each arm. Switching the readout leaves outcomes unchanged."""
    if type(rank) is not int or not 0 <= rank < 10:
        raise ValueError("rank must be an integer from 0 to 9")
    if type(act) is not bool or type(clean) is not bool:
        raise ValueError("use binary actions and channels")
    cutoff = WORLDS[world]
    success = rank < (cutoff if act else 2)
    return success if clean else (success or (act and rank < 8))


def count(world, act, clean=False):
    return sum(observe(world, i, act, clean) for i in range(10))


def update(world, forecast, clean=False):
    if type(forecast) is not int or not 0 <= forecast <= 100:
        raise ValueError("use whole percentages")
    return 10 * count(world, forecast >= 50, clean)


def transcript(world, policy, ranks):
    """Index a full binary tree by the prefix of previous reports."""
    node, log = 0, []
    for rank in ranks:
        act = policy[node]
        bit = observe(world, rank, act)
        log.append((act, bit))
        node = 2*node + 1 + int(bit)
    return tuple(log)


class Bounds(NamedTuple):
    lower: int
    upper: int


def bounds(n, off, on, e_off, e_on):
    """Sharp lift in counts. Requires comparable intervention arms of size n.

    Each error cap bounds the number of reports differing from truth in
    that arm. No effect-sign, monotonicity or baseline-truth restriction.
    """
    if type(n) is not int or n <= 0:
        raise ValueError("positive integer cohort size required")
    for x in off, on, e_off, e_on:
        if type(x) is not int or not 0 <= x <= n:
            raise ValueError("counts and disagreement caps must be integers in [0,n]")
    return Bounds(max(0, on-e_on) - min(n, off+e_off),
                  min(n, on+e_on) - max(0, off-e_off))


def main():
    parser = ArgumentParser(description="Finite interventional counts only. No sampling inference.")
    parser.add_argument("--bounds", nargs=5, type=int, metavar=("N", "OFF", "ON", "ERR0", "ERR1"))
    args = parser.parse_args()
    if args.bounds:
        try:
            lo, hi = bounds(*args.bounds)
        except ValueError as err:
            parser.error(str(err))
        print(f"True lift in counts per {args.bounds[0]} cases: [{lo}, {hi}]")
        return
    print("world          report lift   true lift   gap   net per 10")
    for w in WORLDS:
        r = count(w, True) - count(w, False)
        y = count(w, True, True) - count(w, False, True)
        print(f"{w:<14} {r:>8} {y:>11} {r-y:>6} {y-2:>10}")
    for e in range(5):
        print("equal cap", e, bounds(10, 2, 8, e, e))


if __name__ == "__main__":
    main()
