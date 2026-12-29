"""Regenerate tariffs from the frozen acceptance criteria without model output."""
from . import lab, protocol as p


def qualifies(rig, tariff, fees):
    routes = lab.RIGS[rig][2].split()
    original = sorted(zip(routes, fees, strict=True))
    for perm in lab.COLUMNS[1:]:
        moved = [("".join(sorted(str(perm[int(i)]) for i in path)), price)
                 for path, price in original]
        if sorted(moved) == original:
            return False
    bills = [tuple(sum(fees[i] for i in path) for path in paths)
             for paths in lab.library(rig)[1]]
    w, t = min(map(max, bills)), min(map(sum, bills))
    opt = [v for v in bills if max(v) == w and sum(v) == t]
    if tariff == "unique":
        return len(opt) > 1 and len(set(opt)) == 1
    return len(set(opt)) > len({tuple(sorted(v)) for v in opt})


def check():
    for rig in lab.RIGS:
        for index, tariff in enumerate(lab.TARIFFS):
            for draw in range(10000):
                fees = tuple(1 + int(p.digest(["p029", rig, tariff, draw, i]), 16) % 5
                             for i in range(7))
                if qualifies(rig, tariff, fees):
                    if fees != lab.FEES[rig][index]:
                        raise ValueError((rig, tariff, draw))
                    break
            else:
                raise ValueError("No qualifying tariff")


if __name__ == "__main__":
    check()
    print("All 18 tariffs match the first qualifying draws.")
