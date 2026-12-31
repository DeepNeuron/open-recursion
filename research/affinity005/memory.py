"""Exact inverse for three threshold observations. No access to event logs."""
from argparse import ArgumentParser
from functools import cache
import json

MODES = ('exact', 'local', 'baseline', 'error')


@cache
def count(a, b, z):
    """Split on the last event. Appending B contributes a new pairs."""
    if z < 0 or z > a*b:
        return 0
    if not a or not b:
        return 1
    return count(a-1, b, z) + count(a, b-1, z-a)


def areas(a, b, reading, mode):
    if mode not in MODES or any(type(n) is not int or n < 0 for n in (a, b)):
        raise ValueError('Expected a known mode and nonnegative integer counts')
    if a+b > 100:
        raise ValueError('Interactive solver limited to 100 events')
    if mode == 'local':
        if reading is not None:
            raise ValueError('Omit the transfer reading for local observations')
        return range(a*b+1)
    if type(reading) is not int:
        raise ValueError('Missing or invalid transfer reading')
    low, high = {'exact': (0, 0), 'baseline': (0, 2), 'error': (-1, 1)}[mode]
    return range(max(0, reading-high), min(a*b, reading-low)+1)


def infer(a, b, reading=None, mode='exact'):
    zs = areas(a, b, reading, mode)
    if not zs:
        raise ValueError('Incompatible observation')
    losses, orders = [], []
    for i in range(1, a+1):
        # i is one-based. A_i removes one unit per later B.
        ks = [k for k in range(b+1)
              if max(i*k, zs[0]) <= min((i-1)*b + (a-i+1)*k, zs[-1])]
        losses.append(ks)
        # Row i, column j refers to A_i vs B_j in chronological order.
        orders.append(''.join('<' if j > b-ks[0] else '>' if j <= b-ks[-1] else '?'
                              for j in range(1, b+1)))
    return dict(histories=sum(count(a, b, z) for z in zs),
                areas=list(zs), losses=losses, orders=orders)


def recover(a, b, reading=None, mode='exact', limit=8):
    """Generate up to limit witnesses by peeling the final event."""
    def walk(x, y, z, tail):
        if not x or not y:
            yield 'A'*x + 'B'*y + tail
            return
        if count(x-1, y, z):
            yield from walk(x-1, y, z, 'A'+tail)
        if count(x, y-1, z-x):
            yield from walk(x, y-1, z-x, 'B'+tail)

    from itertools import islice
    answer = infer(a, b, reading, mode)
    words = (w for z in answer['areas'] for w in walk(a, b, z, ''))
    return dict(answer, examples=list(islice(words, limit)))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('a', type=int)
    parser.add_argument('b', type=int)
    parser.add_argument('reading', type=int, nargs='?')
    parser.add_argument('--mode', choices=MODES, default='exact')
    args = parser.parse_args()
    try:
        print(json.dumps(recover(**vars(args)), indent=2))
    except ValueError as error:
        parser.error(str(error))
