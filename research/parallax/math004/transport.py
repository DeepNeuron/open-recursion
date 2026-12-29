"""Dimensionless synthetic transport. All calculations are rational."""
from fractions import Fraction as F

H = (2, 1, 3)
L = ((3, 1, 1), (1, 2, 0), (1, 0, 2))
DT = F(1, 2)
INPUTS = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def energy(x):
    return sum(k*t*t for k, t in zip(H, x, strict=True)) * F(1, 2)


def step(x, u):
    # Solve for the midpoint z, then reflect x through it.
    rows = [[int(i == j) + DT*L[i][j]*H[j]/2 for j in range(3)]
            + [x[i]+DT*u[i]/2] for i in range(3)]
    for i in range(3):
        rows[i] = [a/rows[i][i] for a in rows[i]]
        for j in range(3):
            if i != j:
                rows[j] = [a-rows[j][i]*b for a, b in zip(rows[j], rows[i])]
    z = [row[-1] for row in rows]
    y = [2*a-b for a, b in zip(z, x)]
    effort = [k*a for k, a in zip(H, z)]
    flux = [dot(row, effort) for row in L]
    return y, effort, flux


def run():
    x = (1, 0, -1)
    records = []
    for u in INPUTS:
        y, e, j = step(x, u)
        work = DT*dot(e, u)
        loss = DT*dot(e, j)
        change = energy(y)-energy(x)
        residual = change-work+loss
        if residual or loss < 0 or any(
                b-a != DT*(s-t) for a, b, s, t in zip(x, y, u, j)):
            raise ArithmeticError((x, u, y, e, j, residual, loss))
        records.append((change, work, loss, e, j, residual))
        x = y
    out = []
    for (delta, work, loss, e, j, res), other in zip(records, reversed(records)):
        fake = j[:2] + [other[4][2]]
        out.append(dict(change=str(delta), work=str(work), loss=str(loss),
                        flow=str(j[2]), residual=str(res),
                        reversed_residual=str(delta-work+DT*dot(e, fake))))
    if all(r['reversed_residual'] == '0' for r in out):
        raise ArithmeticError(out)
    return out
