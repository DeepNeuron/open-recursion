"""Optional 010 replay. Load only a trusted checkout with the pinned file digests."""
from hashlib import sha256
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys

if __package__:
    from . import archive, reader, transfer
else:
    import archive
    import reader
    import transfer

PINS = {
    "relay.py": "73116c82fa4a0b033be7708cc5975383de617482bb6248b66191f062adc47f56",
    "frozen.json": "444fd8b790d2c7eda946929033998592df7e9e1a8285e007c928283071f09f80",
}


def load(folder):
    for name, digest in PINS.items():
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError("different 010 checkout")
    spec = importlib.util.spec_from_file_location("relay010", folder / "relay.py")
    relay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(relay)
    return relay, json.loads((folder / "frozen.json").read_text())["policies"]


def pack(card):
    word, observations = card
    return tuple(map(int, word)) + tuple(b for leg in observations for pair in leg for b in pair)


def unpack(bits):
    def arm(start):
        return tuple(bits[j:j+2] for j in range(start, start+8, 2))
    return "".join(map(str, bits[:5])), (arm(5), arm(13))


def replay(folder):
    relay, policies = load(folder)
    tree = transfer.frozen()["1"]["tree"]
    stats = dict(cards=0, exact_twice=0, trials=0, matches=0)
    for policy, word, loads in product(policies, archive.WORDS, archive.LOADS):
        cards, truth = archive.observe(word, loads, (7, 2), 0)
        order = (5, 3, 1, 7, 6, 2, 0, 8, 4)
        recovered = []
        for i in order:
            data = pack(cards[i])
            state = relay.expose(policy, data)
            first, middle = relay.request(policy, state)
            second, last = relay.request(policy, middle)
            stats["cards"] += 1
            stats["exact_twice"] += first == second == data and state == middle == last
            recovered.append(unpack(second))
        for rank, flip in product(range(4), range(6)):
            ask, _ = archive.instrument(rank, loads, int(word[0]), {flip})
            found = reader.attribute(recovered, ask, lambda q: reader.follow(tree, q), True)
            stats["trials"] += 1
            stats["matches"] += {(order[a], order[b]) for a, b in found} == {truth[rank]}
    return stats


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1])), sort_keys=True, indent=2))
