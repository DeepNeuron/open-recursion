"""Infer compatible natural futures without access to the monitored trial."""

from itertools import combinations, product

Setting = tuple[str, int, int]  # site, completed episode steps, external tick
Record = dict[Setting, str]
Candidate = tuple[str, int, str]  # clock, least period, four natural destinations


def select(sync: Record) -> Setting | None:
    """Bridge the first contrast. Query choice sees only aligned records."""
    if any(age != tick for _, age, tick in sync):
        raise ValueError("selection requires aligned records")
    for site in "IX":
        times = sorted(age for x, age, _ in sync if x == site)
        for a, b in combinations(times, 2):
            if sync[site, a, a] != sync[site, b, b]:
                return site, a, b
    return None


def _tables(record, source, period):
    """Unify known successors by site and phase, then fill only missing cells."""
    fixed = {}
    for (x, a, t), y in record.items():
        key = (x, (t if source == "external" else a) % period)
        if fixed.setdefault(key, y) != y:
            return
    holes = [k for k in product("IX", range(period)) if k not in fixed]
    for values in product("IX", repeat=len(holes)):
        table = fixed | dict(zip(holes, values))
        # Both nontrivial permitted periods are prime.
        if period == 1 or any(table[x, i] != table[x, 0] for x, i in table):
            yield table


def infer(record: Record, start: str) -> frozenset[Candidate]:
    """An empty set rejects the assumptions. Keep labels and paths coupled."""
    if start not in ("I", "X") or any(
        x not in ("I", "X") or y not in ("I", "X")
        or type(a) is not int or type(t) is not int or not 0 <= a <= t
        for (x, a, t), y in record.items()
    ):
        raise ValueError("invalid time or site")
    answers = set()
    for source in ("static", "age", "external"):
        for period in ((1,) if source == "static" else (2, 3)):
            for table in _tables(record, source, period):
                x, path = start, ""
                for age in range(4):
                    phase = (age + (11 if source == "external" else 0)) % period
                    x = table[x, phase]
                    path += x
                answers.add((source, period, path))
    return frozenset(answers)


def effects(answers: frozenset[Candidate], monitored: str) -> frozenset[bool]:
    if len(monitored) != 4 or any(x not in "IX" for x in monitored):
        raise ValueError("expected four monitored sites")
    return frozenset(path != monitored for _, _, path in answers)
