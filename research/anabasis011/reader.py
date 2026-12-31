"""Infer causal roles from contrasts alone. No rank, actor or world inputs."""
from itertools import product


def effects(card):
    return tuple(tuple(int(a != b) for a, b in trials) for trials in card[1])


def groups(deck):
    direct, followers = {}, {}
    for slot, card in enumerate(deck):
        joint, isolated = effects(card)
        if not joint[0]:
            if any(joint + isolated):
                raise ValueError("inconsistent reference")
            continue
        if joint == isolated:
            table = direct
        elif not any(isolated):
            table = followers
        else:
            raise ValueError("outside relay model")
        table.setdefault(joint[1:], []).append(slot)
    if direct.keys() != followers.keys() or any(len(direct[k]) != len(followers[k]) for k in direct):
        raise ValueError("unpaired contrast")
    return {k: set(product(v, followers[k])) for k, v in direct.items()}


def ordered(deck):
    families = groups(deck)
    profiles = sorted(families, key=sum)
    if len(profiles) != 4:
        raise ValueError("need four distinct mechanisms to run the tree")
    probes = sorted(range(3), key=lambda i: -sum(row[i] for row in profiles))
    for j, row in enumerate(profiles):
        if [row[i] for i in probes] != [int(i < j) for i in range(3)]:
            raise ValueError("non-nested load profiles")
    return probes, [families[row] for row in profiles]


def follow(tree, ask):
    while isinstance(tree, list):
        tree = tree[1+ask(tree[0])]
    return tree


def attribute(deck, ask, choose, continuous):
    probes, families = ordered(deck)
    if not continuous:
        return set.union(*families)
    choice = choose(lambda i: ask(probes[i]))
    return families[choice]


def compatible(deck, transcript, budget=1):
    """Independent posterior check using raw archive column order."""
    hits = set()
    for row, pairs in groups(deck).items():
        if sum(row[i] != bit for i, bit in transcript) <= budget:
            hits.update(pairs)
    return hits
