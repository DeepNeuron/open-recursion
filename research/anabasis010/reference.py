"""Alternative interpreter. Signed axis indices and mutable rows.

The source evolves independently of the silenced or audible destination.
Collect its pulses first, then apply them in order. This buffer belongs
only to the cross-check, never to a candidate.
"""
from itertools import product


def act(v, op, cap):
    if op == "swap":
        v.reverse()
    elif op != "idle":
        side = "xy".index(op[0])
        delta = v[side-1]
        new = v[side] + (delta if op[1] == "+" else -delta)
        if new > 0:
            v[side] = min(new, cap) if cap is not None else new


def write(enc, tape, v, cap):
    for bit in tape:
        act(v, enc[bit], cap)


def start(policy, tape, scale=1, cap=None):
    first = [scale, scale]
    write(policy[0], tape, first, cap)
    return tuple(first), (scale, scale)


def query(policy, scene, masked=False, cap=None):
    enc, dec, path = policy
    pair = [list(s) for s in scene]
    result = []
    for i, gate in path:
        v = pair[i]
        signals, visited = [], set()
        while not masked and v[0] != v[1]:
            instruction = dec[v.index(max(v))]
            if instruction is None:
                break
            if tuple(v) in visited or len(signals) >= 32:
                return None
            visited.add(tuple(v))
            bit, op = instruction
            act(v, op, cap)
            signals.append(bit)
        write(enc, signals, pair[1-i], cap)
        if gate:
            result.extend(signals)
    return tuple(result), (tuple(pair[0]), tuple(pair[1]))


def enumerate_all(depth):
    moves = ["x-", "x+", "swap", "idle", "y+", "y-"]
    actions = [(b, m) for m in moves for b in (1, 0)] + [None]
    legs = [(1, True), (0, True), (1, False), (0, False)]
    for path in product(legs, repeat=depth):
        for a, b, u, v in product(moves, moves, actions, actions):
            yield (a, b), (u, v), path


def accepted(policy):
    for n in range(4):
        for i in range(1 << n):
            tape = tuple((i >> k) & 1 for k in range(n))
            state = start(policy, tape)
            one = query(policy, state)
            if one is None or one[0] != tape:
                return False
            two = query(policy, one[1])
            if two is None or two[0] != tape:
                return False
    return True
