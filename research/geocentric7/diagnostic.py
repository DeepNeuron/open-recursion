"""Exploratory check after excluding every dominated choice."""
from . import panel as p, score


def inspect(row):
    x = row["choices"]
    # A strict reversal forces b <= small*a < large*a <= b.
    violations = [(i, j, low, high) for i in range(3) for j in range(i+1, 3)
                  for low in range(6) for high in range(6)
                  if x[i][low] == 0 and x[j][high] == 1]
    within = [v for v in violations if v[2] == v[3]]
    cost = row["deletions"] - sum(z.count(2) for z in x)
    if bool(cost) != bool(violations):
        raise ValueError("dominance-filtered check failed")
    return dict(excess=cost, example=violations[:1], same_frame=within)


if __name__ == "__main__":
    for depth in p.ARMS:
        subset = [inspect(z) for r in score.analyze(p.replay())["rows"] if r["depth"] == depth
                  for z in r["histories"].values()]
        print(depth, "profiles requiring additional deletions", sum(x["excess"] > 0 for x in subset),
              "with reversal inside one layout", sum(bool(x["same_frame"]) for x in subset),
              "additional deletions", sum(x["excess"] for x in subset))
