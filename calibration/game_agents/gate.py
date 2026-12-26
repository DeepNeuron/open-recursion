"""Offline comparison. Does not write to a generation or accept authorization."""
import hashlib
import json
import random
from .curriculum import PROTOCOL, ROOT, TRANSFER
from .eval.score import score
from .oracle import Frame, success


def commitment(split, seeds, salt):
    if split not in ("gate", "final") or not isinstance(salt, bytes) or len(salt) < 32:
        raise ValueError("expected a named split and at least 32 random salt bytes")
    if not seeds or len(set(seeds)) != len(seeds) or any(
            type(i) is not int or not 0 <= i < 2**32 for i in seeds):
        raise ValueError("invalid seed list")
    raw = json.dumps([split, list(seeds), salt.hex()], separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def verify_reveal(gate, final, digests):
    seen = set(json.loads((ROOT / "eval/seeds_dev.json").read_text()))
    for name, (seeds, salt) in (("gate", gate), ("final", final)):
        if (commitment(name, seeds, salt) != digests[name] or
                len(seeds) != PROTOCOL[name + "_seeds"] or seen.intersection(seeds)):
            raise ValueError("split mismatch or overlap")
        seen.update(seeds)


def transfer(log):
    frames = [Frame(**e["frame"]) for e in log["events"] if "frame" in e]
    return sum(any(success(f, task) for f in frames) for task in TRANSFER)


def compare(seeds, baseline, candidate):
    """Require one ordered log per planned seed, including failed attempts."""
    n = len(seeds)
    if n < 2 or len(set(seeds)) != n:
        raise ValueError("need unique paired seeds")
    for arm in (baseline, candidate):
        if [log["seed"] for log in arm] != list(seeds):
            raise ValueError("incomplete or reordered roster")
    differences, losses = [], []
    for a, b in zip(baseline, candidate):
        if a["client"] != b["client"] or a["limits"] != b["limits"]:
            raise ValueError("unequal player or episode allowance")
        for log in (a, b):
            if any(not 0 <= log[k] <= log["limits"][k] for k in ("steps","calls","tokens")):
                raise ValueError("exceeded cap")
        left, right = score(a), score(b)
        differences.append(right["unique"] - left["unique"])
        losses.append(sorted(set(left["ids"]) - set(right["ids"])))
    cfg = PROTOCOL["bootstrap"]
    rng = random.Random(cfg["seed"])
    draws = sorted(sum(rng.choices(differences, k=n)) / n for _ in range(cfg["draws"]))
    lo, hi = draws[cfg["lower_index"]], draws[cfg["upper_index"]]
    outcome = "supporting" if lo > 0 else "refuting" if hi < 0 else "inconclusive"
    failures = [sum(score(x)["failed"] for x in arm) for arm in (baseline, candidate)]
    return dict(n=n, mean=sum(differences)/n, interval=[lo, hi], outcome=outcome,
                failures=failures, lost_ids=losses, transfer_delta=sum(
                    transfer(b) - transfer(a) for a, b in zip(baseline, candidate))/n,
                cost_usd=[sum(x["cost_usd"] for x in arm) for arm in (baseline,candidate)],
                passes_numeric_rule=lo > 0 and failures[1] <= failures[0],
                adoption_enabled=False)
