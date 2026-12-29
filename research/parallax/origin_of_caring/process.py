"""Fixed competing processes. The chooser sees traces only, never channel IDs."""
from itertools import pairwise


def pulse(start, table, trace):
    state = start
    for previous, current in pairwise(trace):
        state = (table >> (4*state + 2*previous + current)) & 1
    return state


def choose(start, table, buttons, default, wallet=1):
    requests = [pulse(start, table, trace) for trace in buttons]
    other = 1-default
    if wallet and requests[other] and not requests[default]:
        return other, wallet-1
    return default, wallet


def preview(channel, order):
    return tuple((channel >> i) & 1 for i in order)
