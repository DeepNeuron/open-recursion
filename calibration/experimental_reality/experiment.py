"""Small exact experiments. Columns are successive sensor vectors.

Only integers and fractions are accepted. No tolerance or numerical rank
threshold is implicit. The record checker supports zero or one nuisance
mode on the physical side. The fixed design test supports any mode bounds.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

Vector = tuple[Fraction, ...]
Trace = tuple[Vector, ...]


def _trace(data) -> Trace:
    rows = tuple(tuple(row) for row in data)
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("nonempty rectangular schedule required")
    if any(type(v) not in (int, Fraction) for row in rows for v in row):
        raise TypeError("use exact integers or fractions")
    return tuple(tuple(map(Fraction, row)) for row in rows)


def _rref(rows, m):
    a = [list(map(Fraction, row)) for row in rows]
    pivots = []
    for j in range(m):
        k = len(pivots)
        p = next((i for i in range(k, len(a)) if a[i][j]), None)
        if p is None:
            continue
        a[k], a[p] = a[p], a[k]
        a[k] = [v / a[k][j] for v in a[k]]
        for i, row in enumerate(a):
            if i != k and row[j]:
                a[i] = [x - row[j] * y for x, y in zip(row, a[k], strict=True)]
        pivots.append(j)
    return a, pivots


def _kernel(rows, m):
    a, pivots = _rref(rows, m)
    result = []
    for j in range(m):
        if j not in pivots:
            v = [Fraction(0)] * m
            v[j] = Fraction(1)
            for i, p in enumerate(pivots):
                v[p] = -a[i][j]
            result.append(tuple(v))
    return tuple(result)


def _basis(rows, m):
    a, pivots = _rref(rows, m)
    return tuple(tuple(row) for row in a[: len(pivots)])


def _combine(basis, weights, m):
    return tuple(
        sum((w * b[j] for w, b in zip(weights, basis, strict=True)), Fraction())
        for j in range(m)
    )


def _coords(basis, v):
    """Coordinates for independent basis vectors spanning v."""
    rows = (
        [(*col, x) for col, x in zip(zip(*basis, strict=True), v, strict=True)]
        if basis
        else []
    )
    a, pivots = _rref(rows, len(basis))
    if len(pivots) != len(basis):
        raise ValueError("dependent basis")
    weights = tuple(row[-1] for row in a[: len(basis)])
    if _combine(basis, weights, len(v)) != v:
        raise ValueError("unspanned observation")
    return weights


@dataclass(frozen=True)
class Budget:
    real: int = 1
    fake: int = 1
    real_bad: int = 1
    fake_bad: int = 1

    def __post_init__(self):
        if any(type(k) is not int or k < 0 for k in vars(self).values()):
            raise ValueError("nonnegative integer budgets required")


def _omit(n, k):
    return combinations(range(n), min(n, k))


def collision(settings, budget=Budget()) -> Trace | None:
    """Construct a shared record if any fixed-design obstruction exists."""
    u = _trace(settings)
    n, m = len(u), len(u[0])
    for out in _omit(n, budget.real_bad + budget.fake_bad):
        basis = _basis((v for t, v in enumerate(u) if t not in out), m)
        if len(basis) > budget.real + budget.fake:
            continue
        record = []
        for t, v in enumerate(u):
            if t in out[: budget.real_bad]:
                record.append((Fraction(0),) * m)
            elif t in out:
                record.append(v)
            else:
                # The physical world cancels the first r components.
                # The artifact world synthesizes the rest.
                weights = _coords(basis, v)
                record.append(_combine(basis[budget.real :], weights[budget.real :], m))
        return tuple(record)
    return None


@dataclass(frozen=True)
class Fit:
    omitted: tuple[int, ...]
    modes: Trace
    # On the physical side the first coefficient is the source amplitude.
    weights: tuple[Vector | None, ...]


@dataclass(frozen=True)
class Result:
    physical: Fit | None
    artifact: Fit | None

    @property
    def verdict(self):
        if self.physical and self.artifact:
            return "ambiguous"
        if self.physical:
            return "physical only"
        if self.artifact:
            return "artifact only"
        return "outside model"


def _fake(y, b):
    m = len(y[0])
    for out in _omit(len(y), b.fake_bad):
        basis = _basis((v for t, v in enumerate(y) if t not in out), m)
        if len(basis) <= b.fake:
            return Fit(
                out,
                basis,
                tuple(None if t in out else _coords(basis, v) for t, v in enumerate(y)),
            )
    return None


def _ratio(p, y):
    k = next(i for i, x in enumerate(p) if x)
    a = y[k] / p[k]
    return a if all(a * x == z for x, z in zip(p, y, strict=True)) else None


def _real(u, y, b):
    m = len(u[0])
    for out in _omit(len(y), b.real_bad):
        constraints = []
        avoid = []
        for t, (p, v) in enumerate(zip(u, y, strict=True)):
            if t in out or _ratio(p, v):
                continue
            # A zero vector needs cancellation along p. A nonparallel
            # report requires a mode in span(p,v) outside BOTH lines.
            constraints.extend(_kernel((p, v), m))
            if any(v):
                avoid.extend((p, v))
        basis = _kernel(constraints, m) if b.real else ()
        # Each forbidden line cuts the coefficient curve at most dim-1
        # times, unless the whole space lies in it. Include a zero-mode try.
        tries = 1 + len(avoid) * max(0, len(basis) - 1)
        for k in range(tries):
            g = _combine(basis, tuple(k**i for i in range(len(basis))), m)
            weights = []
            for t, (p, v) in enumerate(zip(u, y, strict=True)):
                if t in out:
                    weights.append(None)
                    continue
                a = _ratio(p, v)
                if a:
                    weights.append((a, Fraction(0)) if b.real else (a,))
                elif not any(g):
                    break
                elif a == 0:
                    ratio = _ratio(p, g)
                    if not ratio:
                        break
                    weights.append((Fraction(1), -1 / ratio))
                elif _ratio(p, g) is not None or _ratio(v, g) is not None:
                    break
                else:
                    weights.append(_coords((p, g), v))
            else:
                return Fit(out, (g,) if b.real else (), tuple(weights))
    return None


def assess(settings, observations, budget=Budget()):
    """Test both hypotheses independently. A poor fit to both is explicit."""
    u, y = _trace(settings), _trace(observations)
    if len(u) != len(y) or len(u[0]) != len(y[0]) or not all(map(any, u)):
        raise ValueError("matching shapes and nonzero settings required")
    if budget.real > 1:
        raise ValueError("record fitting supports at most one physical nuisance mode")
    return Result(_real(u, y, budget), _fake(y, budget))
