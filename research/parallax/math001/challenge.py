"""PRE-3101. Contract oracle implemented with strings and full permutation enumeration."""
from itertools import combinations, permutations, product
from random import Random
from time import monotonic

if __package__:
    from .butterfly import construct
else:
    from butterfly import construct


def digits(n, x):
    return format(x, f"0{n}b")


def wings_at(points, x):
    # Project onto the frozen bits. The whole fiber must be present.
    for mask in product("01", repeat=len(x)):
        if sum(all(m == "1" or a == b for m, a, b in zip(mask, x, y))
               for y in points) == 2 ** mask.count("1"):
            yield int("".join(mask), 2)


def errors(n, wings, out):
    if sorted(wings) != sorted(out) or sorted(out.values()) != sorted(wings):
        return {"permutation"}
    points = {digits(n, x) for x in wings}
    failures = set()
    for i in range(n):
        kept = [x for x in wings if digits(n, x)[i] == digits(n, out[x])[i]]
        if any(digits(n, wings[x])[i] == "1" for x in kept):
            failures.add("wing")
        boundary = sum(not any(x[:i]+x[i+1:] == y[:i]+y[i+1:] and x != y
                               for y in points) for x in points)
        if len(kept) > boundary:
            failures.add("budget")
    return failures


def solutions(n, wings):
    return {ys for ys in permutations(wings) if not errors(n, wings, dict(zip(wings, ys)))}


def panel():
    for k in range(5):
        for group in combinations(range(16), k):
            pts = [digits(4, x) for x in group]
            for masks in product(*(list(wings_at(pts, x)) for x in pts)):
                yield 4, dict(zip(group, masks))
    rng = Random(31001)
    for n in range(4, 9):
        for _ in range(100):
            group = [rng.randrange(2**n)]
            while len(group) < 5:
                x = rng.choice(group) ^ (1 << rng.randrange(n))
                if x not in group:
                    group.append(x)
            pts = [digits(n, x) for x in group]
            yield n, {x: rng.choice(list(wings_at(pts, digits(n, x)))) for x in group}


def controls():
    assert errors(1, {0:0,1:0}, {0:1,1:1}) == {"permutation"}
    assert errors(2, {0:1,1:0,2:0}, {0:2,1:0,2:1}) == {"wing"}
    assert errors(1, {0:0,1:0}, {0:0,1:1}) == {"budget"}


def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    controls()
    started = monotonic()
    total = alternatives = longest = multiple = 0
    for n, w in panel():
        try:
            assert monotonic() - started < 1800
            valid = solutions(n, w)
            ans, length = construct(n, w, audit=True)
            assert set(ans) == set(w) and tuple(ans[x] for x in w) in valid
        except Exception:
            print("first failing case", n, w, flush=True)
            raise
        total += 1
        longest = max(longest, length)
        alternatives += len(valid)
        multiple += len(valid) > 1
    print(dict(cases=total, invalid=0, controls_rejected=3, longest=longest,
               total_valid_permutations=alternatives, multiple_solutions=multiple))


if __name__ == "__main__":
    main()
