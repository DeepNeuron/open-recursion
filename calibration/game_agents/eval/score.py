"""Score one saved episode from its observed frames, ignoring any model claims."""
import json
import math
from pathlib import Path
import sys
from ..oracle import Frame, earned, DAMAGE, DEFEAT

FAILURES = {"crash", "timeout", "malformed"}


def score(log):
    if log["stop"] not in FAILURES | {"step_cap", "call_cap", "token_cap", "terminal"}:
        raise ValueError("incomplete attempt")
    frames = [Frame(**event["frame"]) for event in log["events"] if "frame" in event]
    if (not frames and log["stop"] not in FAILURES or
            max(0, len(frames) - 1) != log["steps"] or
            any(f.done for f in frames[:-1]) or
            bool(frames and frames[-1].done) != (log["stop"] == "terminal")):
        raise ValueError("inconsistent trajectory")
    flags = set().union(*(earned(f) for f in frames))
    reward = math.fsum(f.reward for f in frames)
    return dict(unique=len(flags), ids=sorted(flags), reward=reward,
                reward_pct=100 * reward / 226, floor=max((f.floor for f in frames), default=0),
                boss_damaged=DAMAGE in flags, boss_defeated=DEFEAT in flags,
                calls_per_unlock=log["calls"] / len(flags) if flags else None,
                tokens_per_unlock=log["tokens"] / len(flags) if flags else None,
                failed=log["stop"] in FAILURES, stop=log["stop"], cost_usd=log["cost_usd"])


if __name__ == "__main__":
    print(json.dumps(score(json.loads(Path(sys.argv[1]).read_text())), indent=2))
