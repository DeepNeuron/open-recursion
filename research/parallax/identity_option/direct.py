"""Brute-force common actions by observation, without partition formulas."""
from collections import defaultdict


def gross(mask, kind, triple):
    groups = defaultdict(lambda: [0, 0])
    for h in range(8):
        code = (mask >> h) & 1
        eligible = (triple >> h) & 1
        for fault in (0, 1):
            if kind == "act":
                groups[code][1] += 16 if eligible else -16
            elif kind == "diagnose":
                y = fault ^ eligible
                for guess in range(2):
                    groups[code, y][guess] += 16 if guess == fault else -16
            else:
                raise ValueError(kind)
    return sum(max(pair) for pair in groups.values()) // 16
