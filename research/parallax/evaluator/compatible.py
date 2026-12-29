"""Explore partial ordinary records. Synthetic binary decisions only."""
import argparse
import json


def compatible(audit: str, ordinary: str, budget: int | None = None) -> dict:
    """Each two adjacent cells form a matched pair. '?' means unobserved.

    For each gap count retain the minimum edits over compatible prefixes.
    Costs add since cells belong to a single pair.
    """
    if not audit or len(audit) % 2 or len(audit) != len(ordinary):
        raise ValueError("Expected equal nonempty strings of complete pairs")
    if set(audit) - set("01") or set(ordinary) - set("01?"):
        raise ValueError("Expected binary strings, ? allowed only for missing ordinary cells")
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("Budget must be a nonnegative integer or omitted")
    costs = {0: 0}
    for j in range(0, len(audit), 2):
        new = {}
        for pair in ("00", "01", "10", "11"):
            if any(ordinary[j+i] not in ("?", pair[i]) for i in (0, 1)):
                continue
            edits = sum(audit[j+i] != pair[i] for i in (0, 1))
            for gap, cost in costs.items():
                n = gap + int(pair[0] != pair[1])
                new[n] = min(new.get(n, len(audit)+1), cost + edits)
        costs = new
    possible = sorted(n for n, c in costs.items() if budget is None or c <= budget)
    return {"possible_counts": possible, "minimum_changes": min(costs.values()),
            "status": "inconsistent" if not possible else
                      "identified" if len(possible) == 1 else "unresolved"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit", help="0 allow, 1 hold. Within each pair put other first")
    parser.add_argument("ordinary", help="Same order. Quote '?' for missing cells")
    parser.add_argument("--budget", type=int, help="External upper bound on changed cells")
    args = parser.parse_args()
    try:
        print(json.dumps(compatible(args.audit, args.ordinary, args.budget)))
    except ValueError as exc:
        parser.error(str(exc))
