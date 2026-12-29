"""Read the frozen record as a third party could. No experiment imports."""
import json
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
WORDS = [''.join(w) for n in range(8) for w in product('ab', repeat=n)]
SWAP = str.maketrans('ab', 'ba')


def walk(edges, word):
    state = 0
    for symbol in word:
        state = edges[state * 2 + int(symbol == 'b')]
    return state


def output(edges, mask, word):
    return mask >> walk(edges, word) & 1


def read_log():
    frozen = {}
    for line in (HERE / 'decisions.txt').read_text().splitlines():
        key, first, probes, graph, answer = line.split()
        t = int(key, 16)
        assert t not in frozen
        frozen[t] = (int(first), bytes.fromhex(probes), list(map(int, graph)), int(answer))
    return frozen


def review():
    log = read_log()
    source = {}
    grouping = {}
    counts = Counter()
    for edges in product(range(3), repeat=6):
        source_states = [walk(edges, w) for w in WORDS[:31]]
        dest = [walk(edges, w.translate(SWAP)) for w in WORDS[31:]]
        for m in range(8):
            bits = tuple(m >> q & 1 for q in source_states)
            t = int(''.join(map(str, reversed(bits))), 2)
            source[t] = bits
            # Equality of profiles as a pair set, with no canonical labeling.
            rows = [tuple(output(edges, m, h + w) for w in WORDS[:7]) for h in WORDS[:7]]
            equal = frozenset((i, j) for i in range(7) for j in range(i) if rows[i] == rows[j])
            assert grouping.setdefault(t, equal) == equal
            _, _, f, r = log[t]
            assert tuple(output(f, r, w) for w in WORDS[:31]) == bits
            forecast = [output(f, r, w.translate(SWAP)) for w in WORDS[31:]]
            truth = [m >> q & 1 for q in dest]
            assert forecast == truth
            wrong = [output(f, r, w) for w in WORDS[31:]]
            counts["ignored_errors"] += sum(i != j for i, j in zip(wrong, truth))
            counts["ignored_failed_machines"] += wrong != truth
    assert set(source) == set(log)
    yes = [{t for t, bs in source.items() if bs[i]} for i in range(31)]
    for t, (first, path, _, _) in log.items():
        pool = set(source)
        earliest = None
        for depth, i in enumerate(path):
            if earliest is None and len({grouping[u] for u in pool}) == 1:
                earliest = depth
            assert len(pool) > 1
            # Maximize the number of pairs separated by the next experiment.
            scores = [len(pool & y) * len(pool - y) for y in yes]
            assert max(scores) > 0 and i == scores.index(max(scores))
            pool = pool & yes[i] if source[t][i] else pool - yes[i]
        assert pool == {t}
        assert first == (len(path) if earliest is None else earliest)
        counts['early'] += first < len(path)
    target = json.loads((HERE / 'counts.json').read_text())
    assert counts.pop('early') == len(log) - target['lead']['0']
    assert all(target[k] == v for k, v in counts.items())
    print(f"Replayed {len(log)} fixed paths and all labeled transfers.")


if __name__ == '__main__':
    review()
