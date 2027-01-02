"""Chronological replay. This module never imports either reconstruction routine."""
from hashlib import sha256
import json
from random import Random

START = (70, 66, 62, 58)


def machine(seed):
    rng = Random(seed)

    def transfer(limit):
        donor, recipient = rng.sample(range(4), 2)
        return donor, recipient, rng.randrange(limit+1)

    return [(transfer(2), transfer(3), [transfer(2) for _ in range(t)]) for t in range(5)]


def run(steps, schedule):
    counts = list(START)

    def apply(event):
        donor, recipient, amount = event
        counts[donor] -= amount
        counts[recipient] += amount

    seen = []
    for t, (drift, review, echoes) in enumerate(steps):
        apply(drift)
        if schedule & (1 << t):
            apply(review)
            for earlier in seen:
                apply(echoes[earlier])
            seen.append(t)
    return tuple(counts)


def exposed(seed):
    steps = machine(seed)
    return [run(steps, mask) for mask in range(1, 32)]


def lock():
    def digest(rows):
        return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
    return dict(first=exposed(0), exposed_sha256=[digest(exposed(i)) for i in range(64)])


if __name__ == "__main__":
    print(json.dumps(lock(), indent=2, sort_keys=True))
