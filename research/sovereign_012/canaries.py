from .instrument import MENU, ROOT, canonical, classes, count, decide, invent, old, rotate
import json


def challenges():
    a, b = '001011', '001101'
    taps = invent(a, b)
    x, y = count(a, taps), count(b, taps)
    rows = []

    def add(name, raw, answer, expected, note):
        rows.append(dict(name=name, reading=raw, verdict=answer, expected=expected,
                         wrong=answer is not None and answer != expected, note=note))

    add('clean', x, decide(x, y, x), 0, 'A gives one coincidence.')
    add('rotated copy', None, invent(a, rotate(a, 2)), None,
        'No phase-free count can recover the start tick.')
    repeat = (0, 1, 1)
    u, v = count(a, repeat), count(b, repeat)
    add('repeated taps', u, decide(u, v, u), 0, 'Copying a delay adds no information.')
    r = count(a[::-1], taps)
    add('reversed clock', r, decide(x, y, r), 0, 'Reversing tick order makes A look like B.')
    add('one count error', x-1, decide(x, y, x-1), 0, 'Undercounting A by one gives B.')
    add('missing readout', None, decide(x, y, None), 0, 'Missing is different from zero.')
    u, v = sum(k*k for k in old(a)), sum(k*k for k in old(b))
    add('relabel old counts', u, decide(u, v, u), 0, 'Squaring and summing identical tables fails.')
    r = count(a, (0, 1, 4))
    add('timing slip', r, decide(x, y, r), 0, 'Delay 3 becomes 4 on A.')
    # A third physical record can even agree with the entire old table.
    for n in MENU['lengths']:
        for group in classes(n).values():
            if len(group) < 3:
                continue
            a, b, c = group[:3]
            p = invent(a, b)
            u, v, z = [count(w, p) for w in (a,b,c)]
            if z in (u, v):
                add('outside rival list', z, decide(u, v, z), 2,
                    'An unlisted third record also matches every old measurement.')
                rows[-1].update(rivals=[a, b], hidden=c, taps=p, predictions=[u,v])
                return rows
    raise AssertionError('No third rival found')


if __name__ == '__main__':
    print(json.dumps(dict(schema='sovereign12/1', controls=challenges()), indent=2))
