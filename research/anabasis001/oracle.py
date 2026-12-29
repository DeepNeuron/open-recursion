"""Second derivation for PRE-9317. Integer arithmetic, no learner imports."""


def tenth(x, y):
    q, r = divmod(10 * x, y)
    return q + int(2 * r > y or (2 * r == y and q % 2 == 1))


def cells():
    # Positive pseudo-counts (failures, successes), indexed as in PRE-9317.
    states = [(mass - s, s) for mass in range(2, 13)
              for s in range(1, mass)]
    for i, (f, s) in enumerate(states):
        for j, (g, t) in enumerate(states):
            def equal(zero, one):
                # Compare odds after adding evidence by cross multiplication.
                return (s + one) * (g + zero) == (t + one) * (f + zero)

            def rounded(one):
                return tenth(s + one, f + s + 1) == tenth(t + one, g + t + 1)

            future = all(equal(3 - w, w) for w in range(4))
            yield i, j, future, {
                "current": equal(0, 0),
                "post_one": equal(0, 1),
                "paired": equal(0, 1) and equal(1, 0),
                "current_plus_one": equal(0, 0) and equal(0, 1),
                "tenths": rounded(1) and rounded(0),
            }


def check(rows):
    count = 0
    for actual, expected in zip(rows, cells(), strict=True):
        if actual[:4] != expected:
            raise ValueError((actual, expected))
        count += 1
    return count
