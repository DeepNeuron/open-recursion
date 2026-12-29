"""Public one-shot draw at the frozen-memory commit. Local replay needs no RNG."""
from hashlib import sha256
from itertools import combinations
import json
from math import comb
import os
from pathlib import Path
import secrets

from freeze import snapshot


def calibration(rank):
    if type(rank) is not int or not 0 <= rank < comb(16, 8):
        raise ValueError("invalid calibration rank")
    positives = list(combinations(range(16), 8))[rank]
    return "".join(str(int(h in positives)) for h in range(16))


if __name__ == "__main__":
    if (os.environ["GITHUB_EVENT_NAME"] != "push" or
            os.environ["GITHUB_RUN_ATTEMPT"] != "1" or
            os.environ["GITHUB_REF"] != "refs/heads/parallax/irreversibility-of-forgetting"):
        raise RuntimeError("expected the original freeze push")
    data = Path(__file__).with_name("frozen.json").read_bytes()
    if data != snapshot().encode():
        raise ValueError("memory changed")
    rank = secrets.randbelow(comb(16, 8))
    print("PUBLIC_DRAW " + json.dumps(dict(
        run=int(os.environ["GITHUB_RUN_ID"]), commit=os.environ["GITHUB_SHA"],
        frozen_sha256=sha256(data).hexdigest(), rank=rank, f=calibration(rank)),
        sort_keys=True))
