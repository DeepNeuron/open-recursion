"""The host supplies a single Boolean answer per complete policy."""
from itertools import product
import json

if __package__:
    from . import relay, reference
else:
    import relay, reference


def judge(policy):
    for n in range(4):
        for word in product((0, 1), repeat=n):
            scene = relay.expose(policy, word)
            for _ in range(2):
                reply = relay.request(policy, scene)
                if reply is None or reply[0] != word:
                    return False
                scene = reply[1]
    return True


def freeze():
    result = relay.solve(judge)
    for row in result["counts"]:
        proposals = list(reference.enumerate_all(row["passes"]))
        hits = {p for p in proposals if reference.accepted(p)}
        if len(set(proposals)) != row["tested"] or len(hits) != row["accepted"]:
            raise ValueError("enumerations disagree")
        if hits and hits != set(result["policies"]):
            raise ValueError("different minimum policies")
    return result


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2, sort_keys=True))
