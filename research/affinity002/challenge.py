"""Post-registration attacks. An independent simulator on bit masks.

No imports from the registered solver. Build the diagnostic tree in terms
of partitions of candidate locations. Never use the normal reading bits.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import json

ALL = 63
TWO = [i for i in range(64) if i.bit_count() == 2]
FAULTS = [1 << i for i in range(6)]


def probes(ring, large):
    groups = []
    for start in range(6):
        for width in (1, 2, 3):
            if not ring and start + width > 6:
                continue
            group = sum(1 << (i % 6) for i in range(start, start+width))
            groups.append(((-width if large else width), start, group))
    return groups


def tree(known, remaining, menu, path=()):
    """Follow both loaded outcomes. Minimize worst branch, then break ties."""
    if len(path) == 4 or remaining.bit_count() == 1:
        for bit in FAULTS:
            if bit & remaining:
                yield bit, path, remaining
        return
    candidates = []
    for width, index, mask in menu:
        if mask & ~known:
            continue
        inside, outside = remaining & mask, remaining & ~mask
        if inside and outside:
            candidates.append((max(inside.bit_count(), outside.bit_count()),
                               width, index, mask))
    if candidates:
        mask = min(candidates)[-1]
        for subset in (remaining & mask, remaining & ~mask):
            yield from tree(known, subset, menu, path + ((True, mask),))
    else:
        bit = next(i for i in FAULTS if i & remaining and not i & known)
        yield from tree(known | bit, remaining, menu, path + ((False, bit),))


def code(path):
    return tuple(sorted(sum(2**t for t, (_, mask) in enumerate(path) if bit & mask)
                        for bit in FAULTS))


def accuracy(left, right):
    a, b = left.total(), right.total()
    return str(Fraction(sum(max(b*left[k], a*right[k]) for k in left.keys() | right.keys()),
                        2*a*b))


def challenge(ring, large=False):
    menu = probes(ring, large)
    cache = {}
    for m in range(64):
        if 2 <= m.bit_count() <= 4:
            for fault, path, remaining in tree(m, ALL, menu):
                assert (m, fault) not in cache
                cache[m, fault] = (path, remaining)
    assert len(cache) == 300
    summaries = {
        'ordered': code,
        'ordered_sizes': lambda p: tuple(v.bit_count() for _, v in p),
        'two_probe_prefix': lambda p: code(p[:2]) if len(p) >= 2 else None,
        'four_probe_only': lambda p: code(p) if len(p) == 4 else None,
        'mode_only': lambda p: tuple(load for load, _ in p),
    }
    always = Counter()
    compatible = Counter()
    mirror = Counter()
    changes = 0
    # Pair each acting prior with the two other undemonstrated channels.
    # This is deliberately different from simply cloning the active memory.
    for demo, prior, fault in product(TWO, TWO, FAULTS):
        outcome = cache[demo | prior, fault]
        always[outcome] += 1
        if not demo & prior:
            other = ALL ^ demo ^ prior
            alt = cache[demo | other, fault]
            compatible[outcome] += 1
            mirror[alt] += 1
            changes += code(alt[0]) != code(outcome[0])
    assert compatible == mirror

    def project(counts, fn):
        out = Counter()
        for (path, _), n in counts.items():
            key = fn(path)
            if key is not None:
                out[key] += n
        return out

    measures = {}
    for name, fn in summaries.items():
        x, y = project(compatible, fn), project(always, fn)
        measures[name] = dict(operator=x.total(), observer=y.total(),
                              accuracy=accuracy(x, y))
    active = project(compatible, code)
    passive = project(always, code)
    # With watch and read identical, choosing one of three classes gets
    # the same numerator as the binary problem and a larger denominator.
    return dict(scores=measures, different_shapes=changes,
                three_way=str(Fraction(measures['ordered']['accuracy'])*2/3),
                complementary_accuracy=accuracy(compatible, mirror),
                solved=[sum(n for (_, r), n in c.items() if r.bit_count() == 1)
                        for c in (compatible, always)]), active, passive


def run():
    with open('audit.json', encoding='utf-8') as handle:
        primary = json.load(handle)
    results = {}
    for ring, name in [(True, 'ring'), (False, 'line')]:
        result, active, passive = challenge(ring)
        expected = primary[name]
        assert result['solved'] == [expected['arms'][k]['solved'] for k in ('do','watch')]
        assert expected['cells'] == [
            dict(columns=list(k), do=active[k], watch=passive[k])
            for k in sorted(active.keys() | passive.keys())]
        results[name] = result
        results[name + '_prefer_large'] = challenge(ring, large=True)[0]
    return results


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
