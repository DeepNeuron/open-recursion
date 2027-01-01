"""Black-box discovery. Surface X is bit 1 (mask 2), Y is bit 0 (mask 1)."""
from dataclasses import dataclass
from itertools import combinations

ORDER = (0, 7, 4, 3, 1, 6, 2, 5)


@dataclass
class Finding:
    trials: tuple[int, ...]
    collision: tuple[int, int] | None
    decoders: dict[int, dict[int, int]]
    move: tuple[int, int] | None
    carried: tuple[int, ...]


def discover(read, transplant):
    """Both oracles return two bits as one integer. No latent mode input."""
    records = {}
    for trial in ORDER:
        observed = read(trial)
        for other, value in records.items():
            if value == observed and other // 4 != trial // 4:
                return Finding((*records, trial), (other, trial), {}, None, ())
        records[trial] = observed

    decoders = {}
    for group in (1, 2, 3):
        if any(key & group == key for key in decoders):
            continue
        answer = {}
        for trial, value in records.items():
            key = value & group
            if answer.setdefault(key, trial // 4) != trial // 4:
                break
        else:
            decoders[group] = answer

    # Ties use the first pair in lexicographic order. The two-column
    # lemma guarantees that one pair exposes every nonconstant column.
    donor, recipient = max(combinations(range(8), 2),
                           key=lambda p: (records[p[0]] ^ records[p[1]]).bit_count())
    after = transplant(donor, recipient)
    moved = records[recipient] ^ after
    carried = tuple(key for key in decoders if key & moved == key)
    return Finding(tuple(records), None, decoders, (donor, recipient), carried)
