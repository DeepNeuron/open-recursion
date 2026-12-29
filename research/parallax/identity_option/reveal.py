"""First push samples the seed. Replays derive the complete panel from it."""
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random
import secrets

from freeze import BALANCED, snapshot

TRIPLES = tuple(sum(1 << i for i in t) for t in combinations(range(8), 3))


def inside(t, m):
    return (t & m) in (0, t)


def future(seed):
    if len(seed) != 64 or bytes.fromhex(seed).hex() != seed:
        raise ValueError("invalid draw")
    rng = Random(int(seed, 16))
    for latent in BALANCED:
        for _ in range(8):
            instrument = rng.choice(("act", "diagnose"))
            clustered = rng.randrange(5) < 3
            pool = [t for t in TRIPLES if inside(t, latent) == clustered]
            yield instrument, rng.choice(pool)


if __name__ == "__main__":
    if (os.environ["GITHUB_EVENT_NAME"] != "push" or
            os.environ["GITHUB_RUN_ATTEMPT"] != "1" or
            os.environ["GITHUB_REF"] != "refs/heads/parallax/option-value-of-identity"):
        raise RuntimeError("expected original freeze push")
    data = Path(__file__).with_name("frozen.json").read_bytes()
    if data != snapshot().encode():
        raise ValueError("frozen map mismatch")
    print("PUBLIC_DRAW " + json.dumps(dict(
        run=int(os.environ["GITHUB_RUN_ID"]), commit=os.environ["GITHUB_SHA"],
        frozen_sha256=hashlib.sha256(data).hexdigest(), seed=secrets.token_hex(32)),
        sort_keys=True))
