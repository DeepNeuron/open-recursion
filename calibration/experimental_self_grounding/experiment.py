"""Exact small-instance calibration and finite-window scatter diagnostics."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import inf

Interval = tuple[int | float, int | float]


@dataclass(frozen=True)
class Probe:
    actuator: int
    sensor: int
    reading: int
    radius: int = 0


def _budget(n, upper):
    if type(n) is not int or not 0 <= n <= upper:
        raise ValueError("invalid count or index")
    return n


def _close(n, constraints):
    # A directed arc i -> j bounds p[j] - p[i] from above.
    d = [[inf] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, value, radius in constraints:
        d[v][u] = min(d[v][u], value + radius)
        d[u][v] = min(d[u][v], -value + radius)
    for k in range(n):
        for i in range(n):
            if d[i][k] == inf:
                continue
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return None if any(d[i][i] < 0 for i in range(n)) else d


def _union(intervals):
    result = []
    for lo, hi in sorted(intervals):
        if result and lo <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(result[-1][1], hi))
        else:
            result.append((lo, hi))
    return tuple(result)


@dataclass(frozen=True)
class Rig:
    """Indices are local to each side. Values are integer log2 amplitudes.

    Missing budgets for devices mean no assumption of any nominal units.
    f counts arbitrary probe readings, independently of off-nominal devices.
    """

    actuators: int
    sensors: int
    probes: tuple[Probe, ...]
    f: int = 0
    bad_actuators: int | None = None
    bad_sensors: int | None = None

    def __post_init__(self):
        for n in (self.actuators, self.sensors):
            if type(n) is not int or n < 1:
                raise ValueError("empty device bank")
        _budget(self.f, len(self.probes))
        for k, n in (
            (self.bad_actuators, self.actuators),
            (self.bad_sensors, self.sensors),
        ):
            if k is not None:
                _budget(k, n)
        for e in self.probes:
            _budget(e.actuator, self.actuators - 1)
            _budget(e.sensor, self.sensors - 1)
            if type(e.reading) is not int or type(e.radius) is not int or e.radius < 0:
                raise ValueError("integer log contrast and nonnegative radius required")

    def _graphs(self, copies):
        a, s = self.actuators, self.sensors
        u, v = a + s, a + s + 1
        edges = [(p.actuator, a + p.sensor, p.reading, p.radius) for p in self.probes]
        left = [(i, u, 0, 0) for i in range(a)]
        right = [(v, a + i, 0, 0) for i in range(s)]

        def retain(rows, budget):
            # At most k deletions. Maximal deletions suffice by monotonicity.
            k = len(rows) if budget is None else min(len(rows), copies * budget)
            return combinations(rows, len(rows) - k)

        for measured, act, sense in product(
            retain(edges, self.f),
            retain(left, self.bad_actuators),
            retain(right, self.bad_sensors),
        ):
            yield measured + act + sense

    @property
    def contrasts(self):
        a, s = self.actuators, self.sensors
        u, v = a + s, a + s + 1
        return {
            "medium": (u, v),
            **{f"A{i}": (i, u) for i in range(a)},
            **{f"S{j}": (v, a + j) for j in range(s)},
            **{f"A{i}/A0": (i, 0) for i in range(1, a)},
            **{f"S{j}/S0": (a, a + j) for j in range(1, s)},
        }

    def infer(self) -> dict[str, tuple[Interval, ...]]:
        """Exact integer projections. Different projections need not co-occur."""
        pairs = self.contrasts
        values = {name: [] for name in pairs}
        for graph in self._graphs(1):
            d = _close(self.actuators + self.sensors + 2, graph)
            if d is not None:
                for name, (u, v) in pairs.items():
                    values[name].append((-d[u][v], d[v][u]))
        return {name: _union(bounds) for name, bounds in values.items()}

    def widths(self):
        """Sharp uniform diameter for this design, independent of readings."""
        pairs = self.contrasts
        result = dict.fromkeys(pairs, 0)
        for graph in self._graphs(2):
            d = _close(
                self.actuators + self.sensors + 2,
                ((u, v, 0, r) for u, v, _, r in graph),
            )
            for name, (u, v) in pairs.items():
                result[name] = max(result[name], 2 * d[u][v])
        return result


def scatter(a: Sequence[int], b: Sequence[int], c: Sequence[int]):
    """Exact population moments. Interpret only under the stated factor model."""
    n = len(a)
    if n < 2 or n != len(b) or n != len(c):
        raise ValueError("need three simultaneous traces of equal length >= 2")
    if any(type(x) is not int for trace in (a, b, c) for x in trace):
        raise TypeError("integer traces required")

    def cov(x, y):
        return Fraction(
            n * sum(i * j for i, j in zip(x, y, strict=True)) - sum(x) * sum(y), n * n
        )

    xy, xz, yz = cov(a, b), cov(a, c), cov(b, c)
    if not yz:
        raise ValueError("no witness contrast between the two reference traces")
    if bool(xy) != bool(xz):
        raise ValueError("incompatible cross moments")
    shared = xy * xz / yz
    if xy:
        for trace, power in ((b, xy * yz / xz), (c, xz * yz / xy)):
            if not 0 <= power <= cov(trace, trace):
                raise ValueError("incompatible witness power")
    if not 0 <= shared <= cov(a, a):
        raise ValueError("incompatible focal power")
    return shared, cov(a, a) - shared


def responses(rows: Sequence[Sequence[bool]], f: int):
    """Infer above-threshold responsiveness under the AND model.

    Requires >2f responsive devices on each side. Missing or inconsistent
    reports cannot silently become a device failure.
    """
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("need a complete rectangular response matrix")
    if any(type(bit) is not bool for row in rows for bit in row):
        raise TypeError("missing or non-Boolean response")
    _budget(f, min(len(rows), len(rows[0])))
    actuators = tuple(sum(row) > f for row in rows)
    sensors = tuple(sum(col) > f for col in zip(*rows, strict=True))
    mismatches = sum(
        bit != (actuators[i] and sensors[j])
        for i, row in enumerate(rows)
        for j, bit in enumerate(row)
    )
    if min(sum(actuators), sum(sensors)) <= 2 * f or mismatches > f:
        raise ValueError("record incompatible with the response contract")
    return actuators, sensors


def envelope(
    output: Sequence[int],
    input_variance: tuple[int, int],
    sensitivity: tuple[int, int],
) -> str:
    """Compare finite output variance with a noise-free response contract."""
    if len(output) < 2 or any(type(x) is not int for x in output):
        raise ValueError("need at least two integer samples")
    for lower, upper in (input_variance, sensitivity):
        if type(lower) is not int or type(upper) is not int or not 0 <= lower <= upper:
            raise ValueError("invalid bounds")
    low, high = input_variance
    lo, hi = sensitivity
    n = len(output)
    variance = Fraction(n * sum(x * x for x in output) - sum(output) ** 2, n * n)
    if variance < low * lo**2:
        return "too flat"
    if variance > high * hi**2:
        return "too variable"
    return "unresolved"
