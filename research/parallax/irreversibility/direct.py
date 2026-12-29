"""Independent payoff enumeration. No imports from the regret calculation."""
from collections import defaultdict


def best(group):
    # Sum each real action over the entire indistinguishable group.
    # Routes precede guesses, so the first maximizing index breaks ties.
    values = [sum(column) for column in zip(*group, strict=True)]
    return values[values.index(max(values))]


def evaluate(rows, arm, law=None, price=5, mode="normal"):
    buckets = defaultdict(lambda: defaultdict(list))
    for h, row in enumerate(rows):
        active, vault = row[arm]

        for x in (0, 1):
            signal = None if law is None else x ^ int(law[h])
            if mode == "useless":
                signal = h % 2
            # Four allowed actions, plus an optional superior outside option.
            reward = [0 if r == h >> 3 else -16 for r in range(2)]
            reward.extend(16 if g == x else -16 for g in range(2))
            if mode == "universal":
                reward.append(16)
            buckets[active, signal][vault].append(reward)
    net = reads = gross = 0
    for (active, _), subgroups in buckets.items():
        group = [r for sub in subgroups.values() for r in sub]
        n = len(group)
        vault = next(iter(subgroups))
        rent = len(active)*3 + len(vault)
        value = best(group)
        if vault and mode != "unavailable" and rent + price <= 12:
            recovered = (value if mode == "late" else
                         sum(best(sub) for sub in subgroups.values()))
            if recovered - price*n > value:
                reads += n
                net -= price*n
                value = recovered
        gross += value
        net += value - n*rent
    return gross, net, reads
