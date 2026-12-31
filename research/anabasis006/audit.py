"""Rescore the first native batch against both models and a separate integer meter."""
from hashlib import sha256
import json

if __package__:
    from . import design
else:
    import design


def integer(word, width):
    i = 2**{32: 23, 64: 52}[width]
    bits = []
    for x in word:
        quarters = 4*i + {"A": 1, "B": 3, "C": 2}[x]
        j = min([i, i+1], key=lambda k: (abs(4*k - quarters), k % 2))
        bits.append(str(j-i))
        i = j
    return "".join(bits)


def score(frozen, lines):
    if (sha256(frozen).hexdigest() != "662dbfef6ad62cdc60a3a79206f5d1cdc9ab4d47cdb0164d8f5ea5c03f21135d"
            or design.canonical(design.design()).encode() != frozen):
        raise ValueError("forecast mismatch")
    plan = json.loads(frozen)
    iterator = iter(lines)
    stats = {}
    for width, e in plan["settings"]:
        row = dict(words=0, bits=0, wrong_words=0, wrong_bits=0,
                   integer_errors=0, excluded_witnesses=0)
        for word, (pred, other) in plan["predictions"].items():
            key, y = next(iterator, "").rsplit(" ", 1)
            if key != f"{width} {e} {word}" or len(y) != len(word) or set(y)-set("01"):
                raise ValueError("unexpected reading")
            row["words"] += 1
            row["bits"] += len(y)
            row["wrong_words"] += pred != y
            row["wrong_bits"] += sum(a != b for a, b in zip(pred, y, strict=True))
            row["integer_errors"] += integer(word, width) != y
            row["excluded_witnesses"] += other != y
        stats[f"{width}/{e}"] = row
    if next(iterator, None) is not None:
        raise ValueError("extra data")
    return stats


if __name__ == "__main__":
    print(design.canonical(score((design.HERE / "forecast.json").read_bytes(),
                                 (design.HERE / "observed.txt").read_text().splitlines())), end="")
