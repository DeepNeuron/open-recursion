"""Offline oracle. Craftax uses enum values, not declaration order, for bits."""
from dataclasses import dataclass, asdict
from math import isfinite

SIZE = 67
DAMAGE, DEFEAT = 48, 49


@dataclass(frozen=True)
class Frame:
    glyphs: str
    flags: tuple[bool, ...]
    floor: int  # zero-based player_level
    reward: float
    done: bool

    def __post_init__(self):
        if len(self.flags) != SIZE or any(type(x) is not bool for x in self.flags):
            raise ValueError("expected 67 Boolean flags")
        if type(self.floor) is not int or not 0 <= self.floor <= 8:
            raise ValueError("invalid floor")
        if type(self.reward) not in (int, float) or not isfinite(self.reward):
            raise ValueError("invalid reward")
        if type(self.done) is not bool or not isinstance(self.glyphs, str):
            raise ValueError("invalid frame")

    def record(self):
        return asdict(self)


def earned(frame):
    return {i for i, flag in enumerate(frame.flags) if flag}


def success(frame, task):
    kind, value = task.split(":")
    i = int(value)
    if kind == "flag" and 0 <= i < SIZE:
        return frame.flags[i]
    if kind == "floor" and 1 <= i <= 8:
        return frame.floor >= i
    raise ValueError("unknown goal")
