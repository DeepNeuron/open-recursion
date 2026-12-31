"""Static tables, exact integer losses and finite, offline population sampling."""
from itertools import combinations, product
from math import prod
from random import Random

HISTORIES = range(4)
SITES = (1, 2)  # bit masks
PRIMARY = (1, 4, 39, 2)
WORLDS = {
    "primary": PRIMARY,
    "blind": PRIMARY,  # one common map for the two hints
    "free": (0, 0, 39, 2),
    "noise": (1, 4, 20, 20),
    "severe": (1, 4, 39, 8),
    "expensive": (1, 50, 39, 2),
}


def measure(table, costs=PRIMARY):
    """16 entries: encoder, hint 1, hint 2, readout. Return loss and phenotype."""
    early, late, usual, surprise = costs
    code = table[:4]
    errors = rare = active = 0
    merges = []
    for site in SITES:
        end = [table[4 * site + x] for x in code]
        merges.append({(a, b) for a, b in combinations(HISTORIES, 2) if end[a] == end[b]})
        for h, state in enumerate(end):
            diff = h ^ table[12 + state]
            active += state != 0
            errors += bool(diff & site)
            rare += bool(diff & (3 - site))
    loss = 2 * early * (4 - code.count(0)) + late * active + usual * errors + surprise * rare
    joint = len(set(code)) == 4 and not errors and all(m - n for m, n in zip(merges, merges[::-1]))
    return loss, joint, errors, rare


def population(seed, selected):
    rng = Random(seed)
    pool = [tuple(rng.randrange(4) for _ in range(16)) for _ in range(64)]
    for _ in range(80):
        ranks = [measure(t)[0] for t in pool] if selected else [0] * 64
        best = lambda choices: min(choices, key=ranks.__getitem__)
        children = [pool[best(range(64))]]
        for _ in range(63):
            parent = pool[best([rng.randrange(64) for _ in range(3)])]
            j = rng.randrange(16)
            change = (parent[j] + rng.randrange(1, 4)) % 4
            children.append(parent[:j] + (change,) + parent[j+1:])
        pool = children
    champion = min(pool, key=lambda t: measure(t)[0])
    return {"table": "".join(map(str, champion)), "loss": measure(champion)[0],
            "joint": measure(champion)[1]}


def encoders(k, rent):
    # Same partition => identical downstream possibilities including multiplicity.
    # Keep all cheapest relabellings, counting them without materializing copies.
    groups = {}
    for code in product(range(k), repeat=4):
        blocks = tuple(tuple(i for i in HISTORIES if code[i] == x) for x in dict.fromkeys(code))
        cost = rent * (4 - code.count(0))
        if blocks not in groups or cost < groups[blocks][0]:
            groups[blocks] = [cost, 0]
        if cost == groups[blocks][0]:
            groups[blocks][1] += 1
    return groups


def solve(k, world="primary", advance=False):
    """Eliminate each hint-map entry separately conditional on encoder and readout."""
    early, late, usual, rare = WORLDS[world]
    groups = encoders(k, early)
    optimum, count, joint = float("inf"), 0, 0
    for decoder in product(HISTORIES, repeat=k):
        prices = [[[late * (z != 0) + usual * bool((h ^ d) & site)
                    + rare * bool((h ^ d) & (3-site)) for z, d in enumerate(decoder)]
                   for h in HISTORIES] for site in SITES]
        if world == "blind":
            prices = [[[a+b for a, b in zip(x, y)] for x, y in zip(*prices)]]
        branch_best = [float("inf")] * 2
        for blocks, (rent, mult) in groups.items():
            total = 2 * rent
            ways = mult
            choices = []
            for i, price in enumerate(prices):
                branch = 0
                maps = []
                for block in blocks:
                    costs = [sum(row) for row in zip(*(price[h] for h in block))]
                    low = min(costs)
                    branch += low
                    maps.append([z for z, c in enumerate(costs) if c == low])
                branch_best[i] = min(branch_best[i], rent + branch)
                total += branch
                ways *= k ** (k - len(blocks)) * prod(map(len, maps))
                choices.append(maps)
            if advance or total > optimum:
                continue
            if total < optimum:
                optimum, count, joint = total, 0, 0
            count += ways
            if k == 4 and len(blocks) == 4 and world != "blind":
                # Singleton blocks in history order. Only reachable maps matter here.
                for a, b in product(*(product(*m) for m in choices)):
                    joint += mult * measure(tuple(HISTORIES) + a + b + decoder, WORLDS[world])[1]
        if advance:
            optimum = min(optimum, sum(branch_best))
    return optimum if advance else {"loss": optimum, "tables": count, "joint": joint}
