"""Replay the public seed-17 mock through the frozen wire adapter, without JAX."""
import json
from pathlib import Path
import sys

from .adapter import FrozenQwen, PROFILE_SHA256, ROOT
from ..oracle import Frame
from ..player import play


class RecordedWorld:
    """A single recorded path. A deviation cannot create a new transition."""

    def __init__(self, path):
        self.actions = tuple(path["actions"])
        self.seed = path["seed"]
        self.frames = path["frames"]
        self.path = path["path"]

    def reset(self, seed):
        if seed != self.seed:
            raise ValueError("wrong replay seed")
        self.i = 0
        return Frame(**self.frames[0])

    def step(self, action):
        if self.path[self.i] != action:
            raise ValueError("action diverged from recorded path")
        self.i += 1
        return Frame(**self.frames[self.i])


def demo():
    data = json.loads((ROOT / "demo.json").read_text())
    env = RecordedWorld(data)
    client = FrozenQwen(data["tape"])
    log = play(env, env.seed, client=client)
    if (log["stop"] != "step_cap" or log["steps"] != len(env.path)
            or len(client.receipts) != len(data["tape"])):
        raise ValueError("incomplete adapter replay")
    log["adapter"] = dict(profile_sha256=PROFILE_SHA256, synthetic=True,
                          source="CRAFTAX-001 mock, seed 17", receipts=client.receipts)
    return log


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf-8") as out:
        json.dump(demo(), out, ensure_ascii=False)
