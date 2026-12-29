"""Old paired observations and a fixed decision rule. No future interface."""
from itertools import combinations
import json
from random import Random

DEPTHS = (0, 7, 14, 28)
BALANCED = tuple(m for m in range(1, 256, 2) if m.bit_count() == 4)
PAIRS = tuple(combinations(range(8), 2))


def same(mask, i, j):
    return ((mask >> i) & 1) == ((mask >> j) & 1)


def evidence(latent, repeat):
    # Prior public job number from PARALLAX III fixes the old data stream.
    rng = Random(f"52443897313/{latent}/{repeat}")
    pairs = list(PAIRS)
    rng.shuffle(pairs)
    return [(i, j, same(latent, i, j) ^ (rng.randrange(4) == 0))
            for i, j in pairs]


def retain(past):
    """This selector receives only observed triples (i,j,same?)."""
    def errors(mask):
        return sum(same(mask, i, j) != y for i, j, y in past)
    return min(BALANCED, key=errors)


def snapshot():
    # The table gives the partition codebook for each context.
    # At use time a record holds only the corresponding membership bit.
    rows = []
    for latent in BALANCED:
        for repeat in range(8):
            past = evidence(latent, repeat)
            rows.append([retain(past[:k]) for k in DEPTHS])
    return json.dumps(rows, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    print(snapshot(), end="")
