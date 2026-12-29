"""Construct the earliest guaranteed distinguishing price in an expanded lab."""
from argparse import ArgumentParser


def design(a, b, speed, spacings):
    """Prices at tick t are all nonnegative multiples of spacings[t]."""
    if not 0 <= a < b or speed < 0 or not spacings or min(spacings) < 1:
        raise ValueError("ordered nonnegative starts, nonnegative drift and positive steps required")
    for t, step in enumerate(spacings):
        radius = speed*t
        price = ((a + radius)//step+1)*step
        if price + radius < b:
            return t, price
    return None


def common_paths(a, b, speed, ticks):
    """Fixed legal trajectories certifying failure against any non-separating menu."""
    m = (a+b)//2
    return [(min(m, a+t*speed), max(m, b-t*speed)) for t in range(ticks)]


def audit():
    from .attack import outputs
    checked = 0
    for b in range(1, 21):
        for a in range(b):
            for v in range(5):
                path = common_paths(a, b, v, 5)
                assert path[0] == (a, b)
                for t, (x, y) in enumerate(path):
                    if t:
                        assert max(abs(x-path[t-1][0]), abs(y-path[t-1][1])) <= v
                for grid in ((16, 8, 4, 2, 1), (32, 4, 2), (7, 3, 1)):
                    answers = []
                    for t, step in enumerate(grid):
                        x, y = path[t]
                        for p in range(0, b+1, step):
                            if outputs(a, v, t, p).isdisjoint(outputs(b, v, t, p)):
                                answers.append((t, p))
                            else:
                                # A common response is bonus if p <= x, info if p >= y.
                                assert p <= x or p >= y
                    assert design(a, b, v, grid) == min(answers, default=None)
                    checked += 1
    return checked


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("a", type=int)
    parser.add_argument("b", type=int)
    parser.add_argument("speed", type=int)
    parser.add_argument("--steps", type=int, nargs="+", default=[64, 32, 16, 8, 4, 2, 1])
    args = parser.parse_args()
    plan = design(args.a, args.b, args.speed, args.steps)
    if plan is None:
        print("No guaranteed price. Common paths", common_paths(
            args.a, args.b, args.speed, len(args.steps)))
    else:
        print("Tick", plan[0], "price", plan[1])
