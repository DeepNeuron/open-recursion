"""Stateless local rules on two pairs of positive integer displacements."""
from itertools import product

MOVES = ("idle", "swap", "x+", "y+", "x-", "y-")
READ = (None,) + tuple(product((0, 1), MOVES))
# (source port, audible to the outside)
ROUTES = tuple(product((0, 1), (False, True)))


def move(z, action, cap=None):
    x, y = z
    if action == "x+":
        x += y
    elif action == "y+":
        y += x
    elif action == "x-":
        if x > y:
            x -= y
    elif action == "y-":
        if y > x:
            y -= x
    elif action == "swap":
        x, y = y, x
    elif action != "idle":
        raise ValueError(action)
    return (x, y) if cap is None else (min(x, cap), min(y, cap))


def expose(policy, word, scale=1, cap=None):
    z = rest = (scale, scale)
    for bit in word:
        z = move(z, policy[0][bit], cap)
    return z, rest


def request(policy, scene, masked=False, cap=None):
    """Fresh execution. Only the scene can carry episode-specific information."""
    encode, decode, routes = policy
    devices = list(scene)
    answer = []
    for src, audible in routes:
        for i in range(33):
            x, y = devices[src]
            instr = None if masked or x == y else decode[int(y > x)]
            if instr is None:
                break
            if i == 32:
                return None
            bit, action = instr
            devices[src] = move((x, y), action, cap)
            devices[1-src] = move(devices[1-src], encode[bit], cap)
            if audible:
                answer.append(bit)
    return tuple(answer), tuple(devices)


def policies(depth):
    for enc in product(MOVES, repeat=2):
        for dec in product(READ, repeat=2):
            for schedule in product(ROUTES, repeat=depth):
                yield enc, dec, schedule


def solve(judge):
    counts = []
    for depth in (1, 2):
        winners = []
        size = 0
        for policy in policies(depth):
            size += 1
            if judge(policy):
                winners.append(policy)
        counts.append(dict(passes=depth, tested=size, accepted=len(winners)))
        if winners:
            return dict(counts=counts, policies=winners)
    return dict(counts=counts, policies=[])
