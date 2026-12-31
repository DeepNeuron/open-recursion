"""Post-registration capacity check. Compile a finite table into a one-pass DAG."""
if __package__:
    from .transfer import count, panel
else:
    from transfer import count, panel


def compile_table(values):
    """A square table with a zero first row and column. Saturate at its edge."""
    limit = len(values) - 1
    if limit < 1 or any(len(r) != limit+1 or r[0] != 0 for r in values) or any(values[0]):
        raise ValueError("expected square table with zero borders")
    rows = []

    def column(i):
        return limit + 1 + (i-1)*limit if i else 0

    def pulses(n):
        return limit + limit*limit + n if n else 0

    for i in range(limit):
        rows.append(["L", i+2 if i+1 < limit else column(limit), column(i)])
    for i in range(1, limit+1):
        for j in range(limit):
            hit = column(i)+j+1 if j+1 < limit else pulses(values[i][limit])
            rows.append(["R", hit, pulses(values[i][j])])
    for n in range(max(map(max, values))):
        rows.append(["P", pulses(n)])
    return rows


def counterexample():
    table = [[i*j for j in range(5)] for i in range(5)]
    g = compile_table(table)
    return {"instructions": len(g),
            "calibration_misses": sum(count(g, i, j) != table[i][j]
                                      for i in range(5) for j in range(5)),
            "transfer_misses": sum(count(g, x, y) != x*y for x, y in panel())}


if __name__ == "__main__":
    print(counterexample())
