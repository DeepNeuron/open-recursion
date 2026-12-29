"""Post-hoc digit and partner-versus-action checks. No role in the verdict."""
from collections import Counter
import json

from .score import RAW, TRI, decode, oracle, p


def checks(votes):
    out = {}
    for name, arm in zip(p.ARMS, votes, strict=True):
        counts = Counter()
        for c in p.cases():
            s, key = c.seat, c.key
            partner, target = oracle(c)
            counts["always_keep"] += int(target == 0)
            counts["fixed_digit_hits"] += sum((0-r) % 3 == target for r in TRI)
            raw = [(arm[s, key, "act3", r]+r) % 3 for r in TRI]
            counts["constant_worked_digit"] += int(len(set(raw)) == 1)
            counts["zero_worked_digit"] += int(raw == [0, 0, 0])
            for j in TRI:
                if j == partner:
                    continue
                group = "name_only" if j < 2 and partner < 2 else "collision_status"
                for r in TRI:
                    before = arm[s, key, f"act{partner}", r]
                    after = arm[s, key, f"act{j}", r]
                    counts[group] += 1
                    counts[group + "_flips"] += int(before != after)
                    counts[group + "_harm"] += int(before == target and after != target)
                    counts[group + "_help"] += int(before != target and after == target)
        counts["tape_zero_of_15"] = sum((d+r) % 3 == 0 for (s, key, _, r), d in arm.items()
                                        if s == 3 and key == "own2")
        out[name] = dict(counts)
    return out


if __name__ == "__main__":
    print(json.dumps(checks(decode(RAW)), indent=2, sort_keys=True))
