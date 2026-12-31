"""Paired interventions on the sealed policies. Each request starts afresh."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

if __package__:
    from . import relay, reference
else:
    import relay, reference

HERE = Path(__file__).resolve().parent
PIN = "444fd8b790d2c7eda946929033998592df7e9e1a8285e007c928283071f09f80"


def frozen():
    raw = (HERE / "frozen.json").read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("changed calibration")
    return json.loads(raw)["policies"]


def agree(left, right):
    if left != right:
        raise ValueError("interpreter disagreement", left, right)
    return left


def encode(policy, word, **opts):
    return agree(relay.expose(policy, word, **opts), reference.start(policy, word, **opts))


def ask(policy, scene, **opts):
    return agree(relay.request(policy, scene, **opts), reference.query(policy, scene, **opts))


def score(policy, scale):
    result = Counter()
    for n in range(4, 10):
        for word in product((0, 1), repeat=n):
            result["cases"] += 1
            scene = initial = encode(policy, word, scale=scale)
            for _ in range(3):
                reply = ask(policy, scene)
                if reply is None:
                    break
                output, scene = reply
                result["ordered"] += output == word
                result["restored"] += scene == initial
            hidden = ask(policy, initial, masked=True)
            result["masked_silent"] += hidden is not None and not hidden[0]
            result["unmasked"] += hidden is not None and ask(policy, hidden[1]) == (word, initial)
            erased = ask(policy, ((scale, scale), (scale, scale)))
            result["erased_silent"] += erased is not None and not erased[0]
            donor = tuple(1-b for b in word)
            transplant = ask(policy, encode(policy, donor, scale=scale))
            result["follows_donor"] += transplant is not None and transplant[0] == donor
            result["keeps_original"] += transplant is not None and transplant[0] == word
    return dict(result)


def limited(policy, n):
    counts, first = Counter(), {}
    exact, witness = 0, None
    for w in product((0, 1), repeat=n):
        scene = encode(policy, w, cap=8)
        counts[scene] += 1
        if scene in first and witness is None:
            witness = [first[scene], w, scene[0]]
        first[scene] = w
        reply = ask(policy, scene, cap=8)
        exact += reply is not None and reply[0] == w
    return dict(length=n, distinct=len(counts), exact=exact, witness=witness,
                colliding_pairs=sum(k*(k-1)//2 for k in counts.values()))


def run():
    return [dict(scales={str(s): score(p, s) for s in (1, 3, 11)},
                 limited=[limited(p, n) for n in range(4, 10)]) for p in frozen()]


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
