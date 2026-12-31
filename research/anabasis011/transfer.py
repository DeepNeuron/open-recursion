"""One fixed panel. Retain full error locations via a deterministic index."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from . import archive as world, plan, reader
else:
    import archive as world
    import plan
    import reader

HERE = Path(__file__).resolve().parent
PIN = "b5019fe65a08afae3694ecde892f21a603c8eec32e71325bd147b0e1902fde2b"


def frozen():
    data = (HERE / "frozen.json").read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise ValueError("calibration archive changed")
    return json.loads(data)


def panel():
    for i, placement in enumerate(world.placements()):
        for loads in world.LOADS:
            for rank in range(4):
                yield world.WORDS[i % 4], loads, placement, rank


def run():
    tree = frozen()["1"]["tree"]
    methods = {"minimax": lambda ask: reader.follow(tree, ask), "repeat": plan.branch}
    counts, outside = Counter(), Counter()
    time = {key: Counter() for key in methods}
    failures = []
    example = None
    for i, (word, loads, placement, rank) in enumerate(panel()):
        deck, truth = world.observe(word, loads, placement, rank)
        if truth[rank] != placement:
            raise ValueError("bad shuffle")
        counts["placements_and_worlds"] += 1
        counts["identical_factual"] += len({card[0] for card in deck}) == 1
        a, b = placement
        counts["connected_ties"] += deck[a][1][0] == deck[b][1][0]
        copied, _ = world.observe(word, loads, placement, rank, duplicate=True)
        row = reader.effects(copied[a])[0][1:]
        counts["ambiguous_duplicate"] += len(reader.groups(copied)[row]) > 1
        for flip in range(6):
            counts["trials"] += 1
            for key, choose in methods.items():
                ask, log = world.instrument(rank, loads, int(word[0]), {flip})
                found = reader.attribute(deck, ask, choose, True)
                if found != {placement} or reader.compatible(deck, log) != found or len(log) > 5:
                    failures.append([i, flip, key, log, sorted(found)])
                time[key][str(len(log))] += 1
                counts[key + "_correct"] += found == {placement}
                if key == "minimax":
                    possible = reader.attribute(deck, ask, choose, False)
                    if possible != set(truth):
                        failures.append([i, flip, "historical", sorted(possible)])
                    counts["histories"] += len(truth)
                    counts["unanchored_four"] += len(possible) == 4
                    counts["forced_wrong"] += sum(pair not in found for pair in truth)
                    if example is None and flip == 1:
                        example = dict(word=word, loads=loads, pair=placement, log=log)
        for key, choose in methods.items():
            ask, log = world.instrument(rank, loads, int(word[0]), {1, 2})
            result = reader.attribute(deck, ask, choose, True)
            outside[key + "_wrong"] += result != {placement}
            outside[key + "_trials"] += 1
    return dict(in_model=counts, lengths=time, two_flips=outside,
                failures=failures, example=example)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
