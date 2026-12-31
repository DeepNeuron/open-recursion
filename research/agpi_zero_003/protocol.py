"""Offline proposals for a frozen five-bit function. No reference answers here."""
from dataclasses import dataclass

A, B = 93378399, 840665463
BLOCKS = (8, 7, 6, 5, 4, 2)
CLEAN = {"direct": 32, "vote": 96, "blocks": 38}


@dataclass(frozen=True)
class Result:
    accepted: tuple
    calls: int
    rejected: int | None


def propose(table, mode, ask):
    """ask(length, proposed low bits) must return a plain bool.

    Every guess comes from the same frozen table. Staged answers affect the
    next history, never the table. A returned pair means (key, bit).
    """
    if len(table) != 32 or set(table) - set("01") or mode not in CLEAN:
        raise ValueError("bad table or policy")
    calls = 0

    def query(length, word):
        nonlocal calls
        answer = ask(length, word)
        calls += 1
        if type(answer) is not bool:
            raise ValueError("missing or non-Boolean evidence")
        return answer

    def draft(start, end, state, votes=1):
        word, h = state
        scratch = []
        for i in range(start, end):
            pair = 2*((A >> i) & 1) + ((B >> i) & 1)
            key = 4*h + pair
            guess = int(table[key])
            candidate = word | (guess << i)
            yes = sum(query(i+1, candidate) for _ in range(votes))
            bit = guess if 2*yes > votes else 1-guess
            word |= bit << i
            h = 2*pair + bit
            scratch.append((key, bit))
        return (word, h), scratch

    if mode != "blocks":
        _, changes = draft(0, 32, (0, 0), 3 if mode == "vote" else 1)
        return Result(tuple(changes), calls, None)

    accepted = []
    state = (0, 0)
    for index, size in enumerate(BLOCKS, 1):
        start = len(accepted)
        end = start + size
        pending, changes = draft(start, end, state)
        if not query(end, pending[0]):
            # A rejection spends the only possible inversion. Restore both
            # history and low bits. Neither tentative changes nor keys survive.
            _, replay = draft(start, 32, state)
            return Result(tuple(accepted + replay), calls, index)
        state = pending
        accepted.extend(changes)
    return Result(tuple(accepted), calls, None)
