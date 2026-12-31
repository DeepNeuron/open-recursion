"""Blind questioner. It sees a guess function and a Boolean prefix teacher."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Audit:
    draft: int
    checks: tuple[bool, ...]

    @property
    def minimum_errors(self):
        yes = sum(self.checks)
        return min(len(self.checks) - yes, 1 + yes)

    @property
    def released(self):
        return self.draft if self.minimum_errors == 0 else None


def examine(width, checks, guess, ask):
    """Bits arrive low first. ask(length, candidate) assesses the whole prefix."""
    if type(width) is not int or width < 1 or type(checks) is not int or checks < 0:
        raise ValueError("expected positive width and nonnegative check count")

    def read(length, candidate):
        reply = ask(length, candidate)
        if type(reply) is not bool:
            raise ValueError("a reply must be Boolean")
        return reply

    word = 0
    for i in range(width):
        bit = guess(i, word)
        if type(bit) is not int or bit not in (0, 1):
            raise ValueError("a guess must be an integer bit")
        if not read(i + 1, word | (bit << i)):
            bit ^= 1
        word |= bit << i
    return Audit(word, tuple(read(width, word) for _ in range(checks)))
