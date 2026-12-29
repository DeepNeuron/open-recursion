"""Single-author fallback. Construct from operations, never query the validator."""
from hashlib import sha256
import json
import random
import sys


def generate(seed):
    rng = random.Random(seed)
    rows = []

    def token():
        return rng.randbytes(8).hex()

    def entry(path, value):
        return {'path': path, 'sha256': value}

    def add(group, label, entries):
        rows.append(dict(id=token(), group=group, label=label, artifacts=entries))

    def file():
        return f'run {token()}/Scan-{token()}.dat'

    def value():
        return sha256(rng.randbytes(64)).hexdigest()

    for n in range(16):
        path, first = file(), value()
        at = rng.randrange(9, 64)
        second = first[:at] + format(int(first[at], 16) ^ 1, 'x') + first[at+1:]
        context = [entry(file(), value()) for _ in range(rng.randint(2, 6))]
        repeated = [entry(path, first)] * (1 + n % 3)
        conflict = [entry(path, second)]
        sequence = repeated + context + conflict
        if n % 2:
            rng.shuffle(sequence)
        add('conflict', 'conflict', sequence)
    for n in range(16):
        path, h = file(), value()
        a = [entry(path, h) for _ in range(2 + n % 4)]
        a += [entry(file(), value()) for _ in range(rng.randrange(4))]
        rng.shuffle(a)
        add('repeat', 'clean', a)
    for n in range(8):
        p = file()
        q = [p.swapcase(), p+' ', ' '+p, './'+p][n % 4]
        add('variant', 'clean', [entry(p, value()), entry(q, value())])
    for _ in range(4):
        p = file()
        for _ in range(2):
            add('cross', 'clean', [entry(p, value())])
    for n in range(8):
        p = file()
        add('missing', 'schema', [entry(p, value()), {'path': p}])
        h = value()
        malformed = [h[1:], h+'0', 'x'+h[1:], h.upper(), None, 42, '', h[:-1]+' '][n]
        add('malformed', 'schema', [entry(p, h), entry(p, malformed)])
    rng.shuffle(rows)
    return rows


if __name__ == '__main__':
    print(json.dumps(generate(sys.argv[1]), sort_keys=True, separators=(',', ':')))
