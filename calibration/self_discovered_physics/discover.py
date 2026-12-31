"""Exact, bounded equation search. The last column is the requested reading."""

from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import gcd, isqrt, lcm, prod


def words(width, degree):
    """All products through degree d, with at most two output factors."""
    return tuple(
        w
        for n in range(degree + 1)
        for w in combinations_with_replacement(range(width), n)
        if w.count(width - 1) <= 2
    )


def evaluate(row, terms):
    return tuple(prod((Q(row[i]) for i in w), start=Q(1)) for w in terms)


def primitive(row):
    scale = lcm(*(x.denominator for x in row))
    ints = tuple(int(x * scale) for x in row)
    divisor = gcd(*ints)
    if not divisor:
        return ints
    if next(i for i in ints if i) < 0:
        divisor = -divisor
    return tuple(i // divisor for i in ints)


def kernel(matrix):
    """A rational nullspace basis. These vectors need not exhaust sparse fits."""
    pivots = {}
    for row in matrix:
        v = list(map(Q, row))
        for i, u in pivots.items():
            if v[i]:
                v = [a - v[i] * b for a, b in zip(v, u, strict=True)]
        if not any(v):
            continue
        i = next(j for j, x in enumerate(v) if x)
        v = [a / v[i] for a in v]
        for j, u in list(pivots.items()):
            if u[i]:
                pivots[j] = [a - u[i] * b for a, b in zip(u, v, strict=True)]
        pivots[i] = v
    for i in range(len(matrix[0])):
        if i not in pivots:
            v = [Q(0)] * len(matrix[0])
            v[i] = Q(1)
            for j, u in pivots.items():
                v[j] = -u[i]
            yield primitive(v)


@dataclass(frozen=True)
class Rule:
    degree: int
    coeff: tuple[int, ...]
    width: int

    def predict(self, inputs):
        """Return a unique nonnegative rational root, else withhold."""
        if len(inputs) != self.width - 1:
            raise ValueError("wrong number of inputs")
        terms = words(self.width, self.degree)
        abc = [Q(0)] * 3
        for c, w in zip(self.coeff, terms, strict=True):
            if c:
                abc[w.count(len(inputs))] += c * evaluate((*inputs, 1), (w,))[0]
        c, b, a = abc
        if not a:
            return -c / b if b and -c / b >= 0 else None
        d = b * b - 4 * a * c
        if d < 0:
            return None
        r = Q(isqrt(d.numerator), isqrt(d.denominator))
        if r * r != d:
            return None
        roots = {(-b + s) / (2 * a) for s in (r, -r)}
        valid = [x for x in roots if x >= 0]
        return valid[0] if len(valid) == 1 else None

    def formula(self, names):
        out = ""
        for c, w in zip(self.coeff, words(self.width, self.degree), strict=True):
            if not c:
                continue
            out += (" - " if c < 0 else " + ") if out else ""
            out += str(abs(c)) if abs(c) != 1 or not w else ""
            out += "".join(names[i] for i in w)
        return out + " = 0"


def infer(rows, cap):
    """Expand on inconsistency. An ambiguous basis is a proposal, never a proof."""
    width = len(rows[0])
    for degree in range(1, cap + 1):
        terms = words(width, degree)
        basis = list(kernel([evaluate(row, terms) for row in rows]))
        if not basis:
            continue
        for v in sorted(basis, key=lambda z: (sum(map(bool, z)), sum(map(abs, z)), z)):
            rule = Rule(degree, v, width)
            if all(rule.predict(row[:-1]) == row[-1] for row in rows):
                return rule, len(basis)
        # A combination could still work. Don't silently increase degree.
        return None, len(basis)
    return None, 0


@dataclass(frozen=True)
class Step:
    before: Q | None
    after: Rule | None
    nullity: int


def replay(rows, cap=4):
    history = []
    rule = None
    trace = []
    for row in rows:
        guess = rule.predict(row[:-1]) if rule else None
        history.append(row)
        # Even a hit can eliminate rivals. Retain a successful proposal.
        candidate, dim = infer(history, cap)
        if guess != row[-1]:
            rule = candidate
        trace.append(Step(guess, rule, dim))
    return trace


def reuse(rows, binary, cap):
    """Replace any pair of input columns by a previously inferred reading."""
    from itertools import combinations

    for i, j in combinations(range(len(rows[0]) - 1), 2):
        transformed = []
        for r in rows:
            value = binary.predict((r[i], r[j]))
            if value is None:
                break
            rest = tuple(x for k, x in enumerate(r) if k not in (i, j))
            transformed.append((value, *rest))
        else:
            yield (i, j), infer(transformed, cap)
