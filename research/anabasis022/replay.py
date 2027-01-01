"""Forward simulation. Only the unordered set is sent to the reader."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from . import reader

FROZEN = "26088b7a67fd6a921be2c686824209d4ada590e6accfd6f363908c8909dd7890"


def cores():
    # A start and five switch choices generate every core walk once.
    for initial in range(16):
        for flips in product((1, 2, 4, 8), repeat=5):
            path = [initial]
            for bit in flips:
                path.append(path[-1] ^ bit)
            if len(set(path)) == 6:
                yield path


def templates():
    for path in cores():
        for r in range(5):
            slots = [i for i in range(5) if i != r]
            bare = [sum(((x >> j) % 2) << slot for j, slot in enumerate(slots))
                    for x in path]
            yield r, slots, bare


def generate():
    # Compact bytes keep the full census small. Last four bytes encode
    # register, source, polarity and delay. The initial value is in the path.
    groups = defaultdict(list)
    for r, slots, bare in templates():
        for s, inv in product(slots, range(2)):
            values = [((x >> s) % 2 + inv) % 2 for x in bare]
            for mode, bits in enumerate((values, [0] + values[:-1], [1] + values[:-1])):
                p = bytes(x + (v << r) for x, v in zip(bare, bits))
                groups[bytes(sorted(p))].append(p + bytes((r, s, inv, int(mode > 0))))
    return groups


def arbitrary(groups):
    # Include all 64 register words, restricted to the study's evidence support.
    loose = {key: [] for key in groups}
    for r, _, bare in templates():
        for column in range(64):
            p = bytes(x + (((column >> i) % 2) << r) for i, x in enumerate(bare))
            key = bytes(sorted(p))
            if key in loose:
                loose[key].append(p)
    return loose


def check(key, worlds, loose):
    got = reader.infer(frozenset(key))
    laws = {(tuple(w[:6]), (w[6], w[7], w[8], "lag" if w[9] else "now"))
            for w in worlds}
    reverse = {tuple(w[:6][::-1]) for w in worlds if w[9]}
    directed = {path for path, _ in laws}
    if (got.recording != laws or len(laws) != len(worlds)
            or got.local != set(map(tuple, loose))
            or got.symmetric != directed | reverse):
        raise AssertionError(key)
    return got


def measure(answer):
    counts = {"cases": 1}
    for label, paths in (("local", answer.local), ("recording", answer.directed),
                         ("symmetric", answer.symmetric)):
        exact = len({reader.separations(p) for p in paths}) == 1
        if exact != (len({min(p, p[::-1]) for p in paths}) == 1):
            raise AssertionError("geometry disagreement")
        counts[label + "_geometry"] = int(exact)
        counts[label + "_order"] = int(len(paths) == 1)
    laws = {law for _, law in answer.recording}
    counts.update(
        forced_lag=int(all(law.mode == "lag" for law in laws)),
        register=int(len({law.register for law in laws}) == 1),
        law=int(len(laws) == 1),
        geometry_gain=int(counts["recording_geometry"] and not counts["local_geometry"]),
        geometry_only=counts["recording_geometry"] - counts["recording_order"],
        order_without_law=int(counts["recording_order"] and len(laws) > 1),
    )
    if (counts["local_order"] or counts["symmetric_order"]
            or counts["recording_order"] > counts["forced_lag"]
            or counts["symmetric_geometry"] != counts["recording_geometry"]):
        raise AssertionError(counts)
    return counts


def replay():
    if sha256(Path(reader.__file__).read_bytes()).hexdigest() != FROZEN:
        raise ValueError("reader differs from freeze")
    groups = generate()
    loose = arbitrary(groups)
    archives, worlds, examples = Counter(), Counter(), {}
    histogram = {name: Counter() for name in ("local", "recording", "symmetric")}
    for key, rows in groups.items():
        answer = check(key, rows, loose[key])
        counts = measure(answer)
        archives.update(counts)
        worlds.update({k: len(rows)*v for k, v in counts.items()})
        for name, paths in (("local", answer.local), ("recording", answer.directed),
                            ("symmetric", answer.symmetric)):
            histogram[name][len(paths)] += 1
        for category in ("geometry_only", "recording_order", "geometry_gain", "order_without_law"):
            if counts[category] and (category not in examples or key < examples[category]):
                examples[category] = key
    if not archives["geometry_only"] or not archives["recording_order"]:
        raise AssertionError(archives)
    return dict(by_archive=archives, by_world=worlds, paths_per_archive=histogram,
                example_sets={k: list(v) for k, v in examples.items()})


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
