"""Direct finite inverse problem. No access to graph cuts or the planner."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from research.anabasis014 import keep as prior

HERE = Path(__file__).parent
REGIMES = ('intact', 'missing', 'wrong', 'both', 'absent', 'fresh')


def bits(word):
    return tuple(i for i in range(1, 8) if (word >> (i - 1)) % 2)


def pack(sites):
    return sum(2**(i - 1) for i in sites)


def graph(sites):
    return tuple((i, j) for i, j in combinations(sites, 2)
                 if abs(i - j) in (1, 2, 4) and min(i, j) & abs(i - j) == 0)


def readings(edges, history):
    return tuple(int(history[i] != history[j]) for i, j in edges)


def replace(seq, i, value):
    return seq[:i] + (value,) + seq[i+1:]


def possible(mode, sites, history, edges):
    """Observable trace tuples. None means a located missing reading."""
    if mode == 'absent':
        yield ()
        return
    obs = readings(edges, history)
    if mode == 'fresh':
        yield obs
        for i in sites:
            yield readings(edges, {**history, i: 1-history[i]})
        return
    if mode not in REGIMES[:4]:
        raise ValueError(mode)
    for erased in [None] + (list(range(len(obs))) if mode in ('missing', 'both') else []):
        sample = obs if erased is None else replace(obs, erased, None)
        yield sample
        if mode in ('wrong', 'both'):
            for i, value in enumerate(sample):
                if i != erased:
                    yield replace(sample, i, 1-value)


def observations(mode, sites):
    edges = graph(sites)
    for past in product((0, 1), repeat=len(sites)):
        history = dict(zip(sites, past, strict=True))
        yield history, set(possible(mode, sites, history, edges))


def decode(mode, sites, anchors, sample):
    """All compatible pasts. The decoder receives no hidden response bits."""
    for history, traces in observations(mode, sites):
        if all(history[i] == b for i, b in anchors.items()) and sample in traces:
            yield history


def replay(rows, kept):
    # Materialize the inverse image of every possible observation at once.
    inverse = {}
    for history, samples in rows:
        given = tuple(history[i] for i in kept)
        for sample in samples:
            key = given, sample
            inverse[key] = inverse.get(key, 0) + 1
    return len(inverse), sum(n > 1 for n in inverse.values())


def frozen():
    data = (HERE / 'frozen.json').read_bytes()
    if sha256(data).hexdigest() != '3eb255a030578f6ed952efbbde5e6985d87755393f5add5134036c225383be9e':
        raise ValueError('plan mismatch')
    result = json.loads(data)
    assert len(result) == 127
    return result


def proposals():
    if prior.commitment() != '1a313b45c940dafe2d265a67b04a3947cbb137410016d9109d0e20146279fefa':
        raise ValueError('014 selection mismatch')
    panel = Counter()
    for archive in prior.panel():
        try:
            chosen = prior.keep(archive)
        except ValueError:
            continue
        if len(chosen) < len(archive):
            panel[pack(dict(archive)), pack(dict(chosen))] += 1
    assert panel.total() == 278
    return panel


def audit():
    panel = proposals()
    results = {}
    plans = frozen()
    for r, mode in enumerate(REGIMES):
        totals = Counter()
        by_size = Counter()
        for domain, entry in enumerate(plans, 1):
            sites = bits(domain)
            rows = list(observations(mode, sites))
            allowed = []
            masks = [k for k in range(128) if set(bits(k)) <= set(sites)]
            for k, margin in zip(masks, entry['margins'], strict=True):
                count, ambiguous = replay(rows, bits(k))
                passed = ambiguous == 0
                expect = margin == '*' or (r < 4 and int(margin) > r)
                assert passed == expect, (mode, domain, k, ambiguous)
                totals.update(plans=1, unique=count-ambiguous, ambiguous=ambiguous,
                              approved=int(passed), prior=panel[domain, k] * passed)
                if passed:
                    allowed.append(k)
            least = min(len(bits(k)) for k in allowed)
            ties = [k for k in allowed if len(bits(k)) == least]
            assert ties[0] == (entry['keep'][r] if r < 4 else domain)
            by_size[least] += 1
            if domain == 127:
                seven = dict(size=least, ties=ties, chosen_sites=bits(ties[0]))
        results[mode] = dict(totals, seven=seven, minimum_histogram=dict(by_size))
    return dict(proposals=panel.total(), distinct_masks=len(panel), regimes=results)


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True, indent=2))
