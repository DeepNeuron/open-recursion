"""A simulated causal desk. Only observe() and the contrast callback reach the reader."""
from itertools import permutations

WORDS = ("00101", "11010", "01100", "10011")
LOADS = tuple(permutations(range(3)))


def mechanism(rank, load, cue, alternative, coupled):
    # All channels follow the same cue in the factual run. Change only
    # the local command, holding the cue and unrelated drives fixed.
    command = 1-cue if alternative else cue
    direct = command if rank > load else cue
    follower = direct if coupled else cue
    return direct, follower, cue


def placements():
    for i in range(9):
        for j in range(9):
            if i != j:
                yield i, j


def original(word, rank, loads, role):
    """A local paired trial with the device connected, then isolated.

    Reference load -1 admits every drive. Both arms of each intervention
    have the same factual cue, including the follower's uncoupled arm.
    """
    return tuple(tuple(
        tuple(mechanism(rank, load, int(word[0]), alt, coupled)[role] for alt in (False, True))
        for load in (-1, *loads)) for coupled in (True, False))


def observe(word, loads, placement, current, duplicate=False):
    deck = []
    for j in range(4):
        for role in (0, 1):
            rank = 1 if duplicate and j == 2 else j
            deck.append((word, original(word, rank, loads, role)))
    deck.append((word, original(word, 0, loads, 2)))
    order = [i for i in range(9) if i not in (2*current, 2*current+1)]
    for slot, i in sorted(zip(placement, (2*current, 2*current+1), strict=True)):
        order.insert(slot, i)
    truth = [(order.index(2*j), order.index(2*j+1)) for j in range(4)]
    return tuple(deck[i] for i in order), truth


def instrument(rank, loads, cue, flips):
    """Only paired contrasts are visible. No absolute position or load label."""
    log = []

    def ask(slot):
        a = mechanism(rank, loads[slot], cue, False, True)[0]
        b = mechanism(rank, loads[slot], cue, True, True)[0]
        answer = int(a != b) ^ int(len(log)+1 in flips)
        log.append((slot, answer))
        return answer

    return ask, log
