"""Reset site and event tables. No conventions are supplied to the populations."""
from collections import Counter
from itertools import combinations, product
from random import Random

EVENTS = range(4)
HIDDEN = range(3)


def view(mark, h):
    """Remove bit h, packing the two remaining values in coordinate order."""
    return (mark & ((1 << h)-1)) | ((mark >> (h+1)) << h)


VIEWS = tuple(tuple(view(m, h) for m in range(8)) for h in HIDDEN)


def observations(marks):
    return tuple(tuple(row[m] for m in marks) for row in VIEWS)


def census():
    # For a fixed writer the optimal reader earns one hit per distinct
    # observation in each occlusion. Compress private label permutations.
    results = []
    for bits in (0, 1, 2):
        partitions = Counter()
        for labels in product(range(2**bits), repeat=4):
            order = list(dict.fromkeys(labels))
            partitions[tuple(order.index(x) for x in labels)] += 1
        for inspect in (False, True):
            low, count, examples = 10**6, 0, []
            for marks in product(range(8), repeat=4):
                expense = 24 * inspect + 3 * sum(m.bit_count() for m in marks)
                if expense > low:
                    continue
                projected = observations(marks)
                for private, mult in partitions.items():
                    hits = (sum(len(set(zip(private, v))) for v in projected)
                            if inspect else 3 * len(set(private)))
                    loss = expense + 40 * (12-hits)
                    if loss < low:
                        low, count, examples = loss, 0, []
                    if loss == low:
                        count += mult
                        if not bits and inspect:
                            examples.append(marks)
            results.append({"bits": bits, "inspect": inspect, "writers": count,
                            "cost_at_4": low + 48*bits, "cost_at_1": low + 12*bits})
            if not bits and inspect:
                public = examples
    return results, public


def reader(marks):
    return tuple(v.index(s) for v in observations(marks) for s in EVENTS)


def transfer(codes):
    # Demonstrations provide (event, intact mark). Only an occluded site
    # is available at test. The reader knows no optimality or parity rule.
    out = {}
    for n in range(4):
        queries = Counter()
        for code in codes:
            for shown in combinations(EVENTS, n):
                fits = [w for w in codes if all(w[i] == code[i] for i in shown)]
                for i in EVENTS:
                    if i in shown:
                        continue
                    for h in HIDDEN:
                        s = view(code[i], h)
                        possible = {j for w in fits for j in EVENTS if view(w[j], h) == s}
                        assert i in possible
                        queries[len(possible)] += 1
        out[n] = dict(queries)
    return out


def attacks(codes):
    cross = Counter()
    total = Counter()
    for w in codes:
        d = reader(w)
        for v in codes:
            correct = sum(d[4*h + view(v[i], h)] == i for i in EVENTS for h in HIDDEN)
            cross[correct] += 1
        for i, h in product(EVENTS, HIDDEN):
            total["blank_hits"] += d[4*h] == i
            for j in EVENTS:
                if j != i:
                    total["replacement_follows_donor"] += d[4*h + view(w[j], h)] == j
            for m in HIDDEN:
                if m != h:
                    total["flip_hits"] += d[4*h + view(w[i] ^ (1 << m), h)] == i
        # A fresh optimal reader under TWO known occlusions.
        for kept in HIDDEN:
            total["two_hidden_best_hits"] += len({x >> kept & 1 for x in w})
    return {"cross_hits_per_12": dict(cross), "includes_blank": sum(0 in w for w in codes),
            "rows": 12 * len(codes), **total}


def score(g):
    loss = 24
    for i in EVENTS:
        m = g[i]
        loss += 3 * m.bit_count()
        for h in HIDDEN:
            loss += 40 * (g[4 + 4*h + VIEWS[h][m]] != i)
    return loss


def simulate(seed, selected):
    rng = Random(seed)
    limits = [8]*4 + [4]*12
    pool = [tuple(rng.randrange(k) for k in limits) for _ in range(64)]
    for _ in range(100):
        ranks = [score(g) for g in pool] if selected else [0]*64
        children = [pool[min(range(64), key=ranks.__getitem__)]]
        for _ in range(63):
            parent = pool[min([rng.randrange(64) for _ in range(3)], key=ranks.__getitem__)]
            j = rng.randrange(16)
            x = (parent[j]+rng.randrange(1, limits[j])) % limits[j]
            children.append(parent[:j]+(x,)+parent[j+1:])
        pool = children
    best = min(pool, key=score)
    return ["".join(map(str, best)), score(best), (score(best)-24-3*sum(
        m.bit_count() for m in best[:4])) // 40]


def report():
    modes, codes = census()
    arms = {}
    for name in ("selected", "neutral"):
        rows = [simulate(i, name == "selected") for i in range(32)]
        arms[name] = {"by_seed": rows, "perfect": sum(row[2] == 0 for row in rows),
                      "optimal": sum(row[1] == min(m["cost_at_4"] for m in modes) for row in rows)}
    return {"modes": modes, "conventions": ["".join(map(str, w)) for w in codes],
            "transfer_by_candidate_count": transfer(codes), "attacks": attacks(codes),
            "arms": arms}


if __name__ == "__main__":
    import json
    print(json.dumps(report(), sort_keys=True, indent=2))
